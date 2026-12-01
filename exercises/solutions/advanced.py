"""Reference implementation for the Level 4 async worker-pool exercise.

The pool uses a bounded asyncio.Queue and a fixed set of consumer tasks.
Ordinary job exceptions are captured as JobResult values; cancellation remains
a control-flow signal and is never converted into an ordinary job failure.
"""
from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Generic, TypeVar
from uuid import uuid4

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class JobResult(Generic[T]):
    """Outcome of a single submitted job."""

    job_id: str
    value: T | None = None
    error: Exception | None = None
    timed_out: bool = False

    @property
    def succeeded(self) -> bool:
        """Whether the operation completed without error or timeout."""
        return self.error is None and not self.timed_out


@dataclass(frozen=True, slots=True)
class _Job(Generic[T]):
    job_id: str
    operation: Callable[[], Awaitable[T]]
    completion: asyncio.Future[JobResult[T]]


class PoolClosedError(RuntimeError):
    """Raised when new work is submitted after shutdown begins."""


class AsyncWorkerPool:
    """A single-use async pool with bounded pending work and fixed workers.

    Queue size bounds pending queue entries, not active jobs or submitter tasks.
    Applications must also bound the number of tasks concurrently calling
    submit() to bound total memory use.

    Normal async-context exit drains accepted work. Calling cancel() forces
    active workers to stop and settles queued jobs with CancelledError.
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
        self._queue: asyncio.Queue[_Job[object] | None] = asyncio.Queue(
            maxsize=queue_size
        )
        self._job_timeout = float(job_timeout) if job_timeout is not None else None
        self._workers: list[asyncio.Task[None]] = []
        self._started = False
        self._accepting = False
        self._closed = False
        self._lifecycle_lock = asyncio.Lock()
        self._task_group: asyncio.TaskGroup | None = None

    async def __aenter__(self) -> AsyncWorkerPool:
        if self._started or self._closed:
            raise RuntimeError("worker pool instances are single-use")
        self._started = True
        self._accepting = True
        self._task_group = asyncio.TaskGroup()
        await self._task_group.__aenter__()
        try:
            self._workers = [
                self._task_group.create_task(
                    self._worker(), name=f"async-worker-{index + 1}"
                )
                for index in range(self._worker_count)
            ]
        except BaseException:
            await self._task_group.__aexit__(*__import__("sys").exc_info())
            self._closed = True
            self._accepting = False
            raise
        return self

    async def __aexit__(self, exc_type: object, exc: object, traceback: object) -> bool:
        self._accepting = False
        if exc_type is None:
            await self._drain_and_stop()
            assert self._task_group is not None
            await self._task_group.__aexit__(None, None, None)
        else:
            await self.cancel()
            assert self._task_group is not None
            await self._task_group.__aexit__(exc_type, exc, traceback)
        self._closed = True
        return False

    async def submit(
        self,
        operation: Callable[[], Awaitable[T]],
    ) -> JobResult[T]:
        """Submit an awaitable operation and wait for its recorded outcome.

        Queue waiting has no deadline. job_timeout starts when a worker begins
        executing the operation.
        """
        if not callable(operation):
            raise TypeError("operation must be callable")
        if not self._started or not self._accepting or self._closed:
            raise PoolClosedError("worker pool is not accepting jobs")

        loop = asyncio.get_running_loop()
        completion: asyncio.Future[JobResult[T]] = loop.create_future()
        job = _Job(str(uuid4()), operation, completion)
        async with self._lifecycle_lock:
            if not self._accepting:
                raise PoolClosedError("worker pool is not accepting jobs")
            await self._queue.put(job)
        return await completion

    async def join(self) -> None:
        """Wait until every item put into the queue has been acknowledged."""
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

    async def _execute(self, job: _Job[object]) -> None:
        try:
            if self._job_timeout is None:
                value = await job.operation()
            else:
                async with asyncio.timeout(self._job_timeout):
                    value = await job.operation()
        except TimeoutError:
            result: JobResult[object] = JobResult(
                job_id=job.job_id, timed_out=True
            )
        except asyncio.CancelledError:
            if not job.completion.done():
                job.completion.set_exception(asyncio.CancelledError())
            raise
        except Exception as exc:
            result = JobResult(job_id=job.job_id, error=exc)
        else:
            result = JobResult(job_id=job.job_id, value=value)

        if not job.completion.done():
            job.completion.set_result(result)

    async def _drain_and_stop(self) -> None:
        await self._queue.join()
        for _ in self._workers:
            await self._queue.put(None)
        await self._queue.join()

    async def cancel(self) -> None:
        """Force-stop workers and mark any still-queued jobs as cancelled."""
        self._accepting = False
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
                    job.completion.set_exception(asyncio.CancelledError())
            finally:
                self._queue.task_done()
        self._closed = True
