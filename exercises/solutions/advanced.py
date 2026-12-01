"""Reference implementation for the Level 4 async worker-pool exercise.

A bounded queue supplies backpressure; TaskGroup scopes worker lifetimes.
Ordinary job failures become JobResult values. Cancellation remains a
control-flow signal and is never converted into an ordinary job failure.
"""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from types import TracebackType
from typing import Generic, TypeVar
from uuid import uuid4

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class JobResult(Generic[T]):
    """The recorded outcome of one job; None is a valid successful value."""

    job_id: str
    value: T | None = None
    error: Exception | None = None
    timed_out: bool = False

    @property
    def succeeded(self) -> bool:
        """Return whether the operation completed normally."""
        return self.error is None and not self.timed_out


@dataclass(frozen=True, slots=True)
class _Job:
    job_id: str
    operation: Callable[[], Awaitable[object]]
    completion: asyncio.Future[JobResult[object]]


class PoolClosedError(RuntimeError):
    """Raised when a submission is attempted after shutdown has begun."""


class AsyncWorkerPool:
    """A single-use async worker pool with bounded pending work.

    Submissions waiting for queue capacity are rejected when shutdown starts.
    Jobs already admitted to the queue are drained on normal context exit and
    cancelled by cancel() or exceptional context exit.
    """

    def __init__(
        self,
        *,
        worker_count: int = 4,
        queue_size: int = 20,
        job_timeout: float | None = 10.0,
    ) -> None:
        if isinstance(worker_count, bool) or not isinstance(worker_count, int):
            raise TypeError("worker_count must be an integer")
        if worker_count < 1:
            raise ValueError("worker_count must be at least 1")
        if isinstance(queue_size, bool) or not isinstance(queue_size, int):
            raise TypeError("queue_size must be an integer")
        if queue_size < 1:
            raise ValueError("queue_size must be at least 1")
        if job_timeout is not None:
            if isinstance(job_timeout, bool) or not isinstance(job_timeout, (int, float)):
                raise TypeError("job_timeout must be a number or None")
            if job_timeout <= 0:
                raise ValueError("job_timeout must be greater than 0")

        self._worker_count = worker_count
        self._queue: asyncio.Queue[_Job | None] = asyncio.Queue(maxsize=queue_size)
        self._job_timeout = float(job_timeout) if job_timeout is not None else None
        self._workers: list[asyncio.Task[None]] = []
        self._started = False
        self._accepting = False
        self._closed = False
        self._lifecycle_lock = asyncio.Lock()
        self._shutdown_event = asyncio.Event()
        self._pending_enqueues: set[asyncio.Task[None]] = set()
        self._task_group: asyncio.TaskGroup | None = None
        self._entered = False

    async def __aenter__(self) -> AsyncWorkerPool:
        if self._entered:
            raise RuntimeError("worker pool instances are single-use")
        self._entered = True
        self._started = True
        self._accepting = True

        group = asyncio.TaskGroup()
        await group.__aenter__()
        self._task_group = group
        try:
            self._workers = [
                group.create_task(self._worker(), name=f"async-worker-{index + 1}")
                for index in range(self._worker_count)
            ]
        except BaseException:
            self._accepting = False
            self._closed = True
            self._shutdown_event.set()
            import sys

            await group.__aexit__(*sys.exc_info())
            raise
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        try:
            if exc_type is None:
                if not self._closed:
                    await self._drain_and_stop()
                assert self._task_group is not None
                await self._task_group.__aexit__(None, None, None)
            else:
                await self.cancel()
                assert self._task_group is not None
                await self._task_group.__aexit__(exc_type, exc, traceback)
        finally:
            self._closed = True
            self._accepting = False
            self._shutdown_event.set()
        return False

    async def submit(self, operation: Callable[[], Awaitable[T]]) -> JobResult[T]:
        """Enqueue an awaitable operation and wait for its final outcome.

        job_timeout applies only after a worker starts the operation; queue
        waiting is governed by backpressure and has no implicit deadline.
        """
        if not callable(operation):
            raise TypeError("operation must be callable")
        if not self._started or not self._accepting or self._closed:
            raise PoolClosedError("worker pool is not accepting jobs")

        loop = asyncio.get_running_loop()
        completion: asyncio.Future[JobResult[object]] = loop.create_future()
        job = _Job(str(uuid4()), operation, completion)

        enqueue_task: asyncio.Task[None] | None = None
        async with self._lifecycle_lock:
            if not self._accepting:
                raise PoolClosedError("worker pool is not accepting jobs")
            try:
                # Admit immediately whenever capacity already exists. This
                # makes acceptance atomic with the lifecycle check.
                self._queue.put_nowait(job)
            except asyncio.QueueFull:
                # Only genuinely blocked producers need a background put task.
                enqueue_task = asyncio.create_task(self._queue.put(job))
                self._pending_enqueues.add(enqueue_task)

        if enqueue_task is not None:
            shutdown_task = asyncio.create_task(self._shutdown_event.wait())
            try:
                done, _ = await asyncio.wait(
                    (enqueue_task, shutdown_task),
                    return_when=asyncio.FIRST_COMPLETED,
                )
                if enqueue_task not in done or (
                    enqueue_task.cancelled() and self._shutdown_event.is_set()
                ):
                    if not enqueue_task.done():
                        enqueue_task.cancel()
                    await asyncio.gather(enqueue_task, return_exceptions=True)
                    raise PoolClosedError(
                        "worker pool shut down before the job was admitted"
                    )
                await enqueue_task
            except BaseException:
                if not enqueue_task.done():
                    enqueue_task.cancel()
                    await asyncio.gather(enqueue_task, return_exceptions=True)
                raise
            finally:
                shutdown_task.cancel()
                await asyncio.gather(shutdown_task, return_exceptions=True)
                self._pending_enqueues.discard(enqueue_task)

        result = await asyncio.shield(completion)
        return JobResult(
            job_id=result.job_id,
            value=result.value,  # type: ignore[arg-type]
            error=result.error,
            timed_out=result.timed_out,
        )

    async def join(self) -> None:
        """Wait until all queue items have been acknowledged, regardless of outcome."""
        await self._queue.join()

    async def _worker(self) -> None:
        while True:
            job = await self._queue.get()
            try:
                if job is None:
                    return
                await self._execute(job)
            finally:
                self._queue.task_done()

    async def _execute(self, job: _Job) -> None:
        try:
            if self._job_timeout is None:
                value = await job.operation()
            else:
                timeout_scope = asyncio.timeout(self._job_timeout)
                try:
                    async with timeout_scope:
                        value = await job.operation()
                except TimeoutError:
                    if not timeout_scope.expired():
                        raise
                    result = JobResult[object](job_id=job.job_id, timed_out=True)
                    if not job.completion.done():
                        job.completion.set_result(result)
                    return
        except asyncio.CancelledError:
            if not job.completion.done():
                job.completion.cancel()
            raise
        except Exception as exc:
            result = JobResult[object](job_id=job.job_id, error=exc)
        else:
            result = JobResult[object](job_id=job.job_id, value=value)

        if not job.completion.done():
            job.completion.set_result(result)

    async def _stop_accepting(self) -> None:
        async with self._lifecycle_lock:
            self._accepting = False
            self._shutdown_event.set()
            pending = tuple(self._pending_enqueues)
            for enqueue_task in pending:
                enqueue_task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)

    async def _drain_and_stop(self) -> None:
        await self._stop_accepting()
        await self._queue.join()
        for _ in self._workers:
            await self._queue.put(None)
        await self._queue.join()

    async def cancel(self) -> None:
        """Force cancellation of active workers and still-queued submissions."""
        if self._closed:
            return
        await self._stop_accepting()

        for worker in self._workers:
            worker.cancel()
        await asyncio.gather(*self._workers, return_exceptions=True)

        while True:
            try:
                job = self._queue.get_nowait()
            except asyncio.QueueEmpty:
                break
            try:
                if job is not None and not job.completion.done():
                    job.completion.cancel()
            finally:
                self._queue.task_done()
        self._closed = True
