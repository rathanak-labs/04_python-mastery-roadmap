"""Reference implementation for the Level 4 async worker-pool exercise.

A bounded queue provides backpressure, TaskGroup owns worker lifetimes, and
normal job failures are returned as values so one failed job does not kill
unrelated work. Cancellation is deliberately allowed to propagate.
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
class _Job(Generic[T]):
    job_id: str
    operation: Callable[[], Awaitable[T]]
    completion: asyncio.Future[JobResult[T]]


class PoolClosedError(RuntimeError):
    """Raised when a submission is attempted after shutdown has begun."""


class AsyncWorkerPool:
    """A single-use async worker pool with bounded pending work.

    Queue capacity bounds pending queue entries, not active jobs or producer
    tasks. Applications should bound the number of concurrent submitters too.

    Normal context exit drains accepted jobs. cancel() is the explicit forced
    shutdown operation: it cancels active jobs and settles queued submissions.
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
            await group.__aexit__(*__import__("sys").exc_info())
            raise
        return self

    async def __aexit__(self, exc_type: object, exc: object, traceback: object) -> bool:
        self._accepting = False
        try:
            if exc_type is None:
                await self._drain_and_stop()
                assert self._task_group is not None
                await self._task_group.__aexit__(None, None, None)
            else:
                await self.cancel()
                assert self._task_group is not None
                await self._task_group.__aexit__(exc_type, exc, traceback)
        finally:
            self._closed = True
        return False

    async def submit(
        self,
        operation: Callable[[], Awaitable[T]],
    ) -> JobResult[T]:
        """Enqueue an awaitable operation, then await its outcome.

        job_timeout applies only after a worker starts the operation. Queue
        waiting is intentionally governed by backpressure, not this timeout.
        """
        if not callable(operation):
            raise TypeError("operation must be callable")
        if not self._started or not self._accepting or self._closed:
            raise PoolClosedError("worker pool is not accepting jobs")

        loop = asyncio.get_running_loop()
        completion: asyncio.Future[JobResult[T]] = loop.create_future()
        job = _Job(str(uuid4()), operation, completion)

        # Hold the lock while waiting for queue capacity. Shutdown takes this
        # same lock before closing admission, so no accepted submitter can be
        # left blocked behind already-enqueued stop sentinels.
        async with self._lifecycle_lock:
            if not self._accepting:
                raise PoolClosedError("worker pool is not accepting jobs")
            await self._queue.put(job)

        try:
            return await completion
        except asyncio.CancelledError:
            # If the caller loses interest after enqueueing, the worker still
            # consumes the job, but avoids setting a result on a cancelled future.
            raise

    async def join(self) -> None:
        """Wait for all queued items to be acknowledged, successful or not."""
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
            result: JobResult[object] = JobResult(job_id=job.job_id, timed_out=True)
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
        async with self._lifecycle_lock:
            self._accepting = False
        await self._queue.join()
        for _ in self._workers:
            await self._queue.put(None)
        await self._queue.join()

    async def cancel(self) -> None:
        """Force cancellation of active workers and still-queued submissions."""
        async with self._lifecycle_lock:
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
