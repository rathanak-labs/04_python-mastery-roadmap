from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse


def parse_host(url: str) -> str:
    return urlparse(url).hostname or ""


urls = ["https://python.org", "https://example.com"]
with ThreadPoolExecutor(max_workers=2) as pool:
    hosts = list(pool.map(parse_host, urls))
assert hosts == ["python.org", "example.com"]
# Demonstrates task submission; CPU-bound Python work may not speed up with threads.


# Deeper concurrency examples: futures, thread shutdown, asyncio cancellation,
# TaskGroup ownership, and bounded producer/consumer work.

import asyncio
from concurrent.futures import as_completed
from threading import Event, Thread


def delayed_square(value: int) -> int:
    """Small deterministic task used to demonstrate Future result handling."""
    return value * value


with ThreadPoolExecutor(max_workers=3) as executor:
    submitted = [executor.submit(delayed_square, value) for value in range(5)]
    completion_results = [future.result() for future in as_completed(submitted)]

assert sorted(completion_results) == [0, 1, 4, 9, 16]


def cooperative_worker(stop_event: Event, completed: list[int]) -> None:
    """A worker exits when its owner signals shutdown."""
    value = 0
    while not stop_event.is_set():
        completed.append(value)
        value += 1


stop_event = Event()
completed_values: list[int] = []
thread = Thread(target=cooperative_worker, args=(stop_event, completed_values))
thread.start()
stop_event.set()
thread.join(timeout=2)
assert not thread.is_alive()


async def async_task_group_total(values: list[int]) -> int:
    results: list[int] = []

    async def worker(value: int) -> None:
        await asyncio.sleep(0)
        results.append(value * value)

    async with asyncio.TaskGroup() as group:
        for value in values:
            group.create_task(worker(value))

    return sum(results)


assert asyncio.run(async_task_group_total([1, 2, 3])) == 14


async def async_timeout_cleanup() -> bool:
    cleaned_up = False

    async def slow_operation() -> None:
        nonlocal cleaned_up
        try:
            await asyncio.sleep(10)
        finally:
            cleaned_up = True

    try:
        async with asyncio.timeout(0.001):
            await slow_operation()
    except TimeoutError:
        return cleaned_up
    raise AssertionError("the timeout should have expired")


assert asyncio.run(async_timeout_cleanup())


async def bounded_square_demo(values: list[int], worker_count: int = 2) -> list[int]:
    if worker_count < 1:
        raise ValueError("worker_count must be positive")

    queue: asyncio.Queue[tuple[int, int] | None] = asyncio.Queue(
        maxsize=worker_count
    )
    results: list[int | None] = [None] * len(values)

    async def worker() -> None:
        while True:
            item = await queue.get()
            try:
                if item is None:
                    return
                index, value = item
                await asyncio.sleep(0)
                results[index] = value * value
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        for _ in range(worker_count):
            group.create_task(worker())

        for index, value in enumerate(values):
            await queue.put((index, value))

        await queue.join()
        for _ in range(worker_count):
            await queue.put(None)

    return [value for value in results if value is not None]


assert asyncio.run(bounded_square_demo([2, 4, 6])) == [4, 16, 36]
try:
    asyncio.run(bounded_square_demo([1], worker_count=0))
except ValueError:
    pass
else:
    raise AssertionError("worker_count=0 should fail")
