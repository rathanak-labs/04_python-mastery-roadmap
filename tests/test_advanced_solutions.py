from __future__ import annotations

import asyncio
from collections.abc import Callable, Coroutine
from typing import Any

import pytest

from exercises.solutions.advanced import AsyncWorkerPool, PoolClosedError


def async_test(function: Callable[..., Coroutine[Any, Any, Any]]) -> Callable[..., None]:
    """Run a coroutine test without requiring a third-party pytest plugin."""

    def wrapped(*args: Any, **kwargs: Any) -> None:
        asyncio.run(function(*args, **kwargs))

    return wrapped


@async_test
async def test_pool_processes_jobs_and_respects_worker_limit() -> None:
    active = 0
    maximum_active = 0

    async def operation(value: int) -> int:
        nonlocal active, maximum_active
        active += 1
        maximum_active = max(maximum_active, active)
        try:
            await asyncio.sleep(0.005)
            return value * 2
        finally:
            active -= 1

    async with AsyncWorkerPool(worker_count=2, queue_size=2) as pool:
        results = await asyncio.gather(
            *(pool.submit(lambda value=value: operation(value)) for value in range(8))
        )

    assert [result.value for result in results] == [0, 2, 4, 6, 8, 10, 12, 14]
    assert all(result.succeeded for result in results)
    assert maximum_active <= 2


@async_test
async def test_job_exception_is_recorded_and_pool_continues() -> None:
    async def fail() -> None:
        raise ValueError("bad input")

    async with AsyncWorkerPool(worker_count=1) as pool:
        failed = await pool.submit(fail)
        succeeded = await pool.submit(lambda: _constant("ok"))

    assert isinstance(failed.error, ValueError)
    assert str(failed.error) == "bad input"
    assert succeeded.value == "ok"


@async_test
async def test_timeout_is_reported_as_job_outcome() -> None:
    async with AsyncWorkerPool(job_timeout=0.01) as pool:
        result = await pool.submit(lambda: asyncio.sleep(1))

    assert result.timed_out
    assert not result.succeeded


@async_test
async def test_job_raised_timeout_error_is_not_misclassified() -> None:
    async def fail_with_timeout() -> None:
        raise TimeoutError("raised by the operation")

    async with AsyncWorkerPool(job_timeout=1) as pool:
        result = await pool.submit(fail_with_timeout)

    assert not result.timed_out
    assert isinstance(result.error, TimeoutError)
    assert str(result.error) == "raised by the operation"


@async_test
async def test_bounded_queue_applies_backpressure() -> None:
    started = asyncio.Event()
    release = asyncio.Event()

    async def blocked() -> str:
        started.set()
        await release.wait()
        return "done"

    async with AsyncWorkerPool(worker_count=1, queue_size=1) as pool:
        first = asyncio.create_task(pool.submit(blocked))
        await started.wait()
        second = asyncio.create_task(pool.submit(blocked))
        await asyncio.sleep(0)
        third = asyncio.create_task(pool.submit(blocked))
        await asyncio.sleep(0)
        assert not third.done()
        release.set()
        await asyncio.gather(first, second, third)


@async_test
async def test_normal_exit_drains_accepted_work_and_rejects_new_work() -> None:
    completed: list[int] = []

    async with AsyncWorkerPool(worker_count=2) as pool:
        submissions = [
            asyncio.create_task(pool.submit(lambda value=value: _append(completed, value)))
            for value in range(6)
        ]
        results = await asyncio.gather(*submissions)

    assert all(result.succeeded for result in results)
    assert sorted(completed) == list(range(6))
    with pytest.raises(PoolClosedError):
        await pool.submit(lambda: _constant(None))


@async_test
async def test_cancel_cancels_active_and_queued_submissions() -> None:
    started = asyncio.Event()
    never = asyncio.Event()

    async def blocked() -> str:
        started.set()
        await never.wait()
        return "unreachable"

    pool = AsyncWorkerPool(worker_count=1, queue_size=2)
    await pool.__aenter__()
    active = asyncio.create_task(pool.submit(blocked))
    await started.wait()
    queued = asyncio.create_task(pool.submit(blocked))
    await asyncio.sleep(0)

    await pool.cancel()
    with pytest.raises(asyncio.CancelledError):
        await active
    with pytest.raises(asyncio.CancelledError):
        await queued
    await pool.__aexit__(None, None, None)


@async_test
async def test_cancel_unblocks_submitter_waiting_for_full_queue() -> None:
    started = asyncio.Event()
    never = asyncio.Event()

    async def blocked() -> str:
        started.set()
        await never.wait()
        return "unreachable"

    pool = AsyncWorkerPool(worker_count=1, queue_size=1)
    await pool.__aenter__()
    active = asyncio.create_task(pool.submit(blocked))
    await started.wait()
    queued = asyncio.create_task(pool.submit(blocked))
    await asyncio.sleep(0)
    blocked_submitter = asyncio.create_task(pool.submit(blocked))
    await asyncio.sleep(0)
    assert not blocked_submitter.done()

    await asyncio.wait_for(pool.cancel(), timeout=1)
    with pytest.raises(asyncio.CancelledError):
        await active
    with pytest.raises(asyncio.CancelledError):
        await queued
    with pytest.raises(PoolClosedError):
        await blocked_submitter
    await pool.__aexit__(None, None, None)


@async_test
async def test_cancelled_submitter_does_not_cancel_job_completion() -> None:
    started = asyncio.Event()
    release = asyncio.Event()
    completed: list[str] = []

    async def blocked() -> str:
        started.set()
        await release.wait()
        completed.append("finished")
        return "done"

    async with AsyncWorkerPool(worker_count=1) as pool:
        submission = asyncio.create_task(pool.submit(blocked))
        await started.wait()
        submission.cancel()
        with pytest.raises(asyncio.CancelledError):
            await submission
        release.set()
        await pool.join()

    assert completed == ["finished"]


@pytest.mark.parametrize(
    ("kwargs", "exception"),
    [
        ({"worker_count": 0}, ValueError),
        ({"queue_size": 0}, ValueError),
        ({"job_timeout": 0}, ValueError),
        ({"worker_count": True}, TypeError),
        ({"queue_size": True}, TypeError),
        ({"job_timeout": True}, TypeError),
    ],
)
def test_invalid_configuration_is_rejected(
    kwargs: dict[str, object], exception: type[Exception]
) -> None:
    with pytest.raises(exception):
        AsyncWorkerPool(**kwargs)


async def _constant(value: object) -> object:
    return value


async def _append(values: list[int], value: int) -> int:
    await asyncio.sleep(0)
    values.append(value)
    return value
