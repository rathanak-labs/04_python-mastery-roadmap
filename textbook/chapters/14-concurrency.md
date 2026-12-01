# Chapter 14 — Concurrency

**Level:** Advanced · **Prerequisites:** Chapters 01–13 · **Python:** 3.11+

## Learning outcomes
Distinguish concurrency and parallelism, select threads/processes/asyncio for the workload, protect shared state, understand event-loop scheduling and cancellation, and prevent deadlocks and unbounded work.

## 1. The problem: waiting and throughput
A sequential program completes one operation before starting the next. If an operation spends most of its time waiting for a network or disk, the CPU may sit idle. Concurrency overlaps operations. Parallelism executes operations simultaneously on multiple execution resources.

Choose a concurrency model based on the bottleneck:
- **Threads:** useful for blocking I/O and libraries that release the GIL.
- **Processes:** useful for CPU-bound Python work when the work is large enough to justify process and serialization overhead.
- **asyncio:** useful for many I/O operations when the libraries support non-blocking async I/O.

## 2. Threads and shared memory

~~~python
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

def host_name(url: str) -> str:
    return urlparse(url).hostname or ""

urls = ["https://python.org", "https://example.com"]
with ThreadPoolExecutor(max_workers=2) as pool:
    hosts = list(pool.map(host_name, urls))
print(hosts)
~~~

ThreadPoolExecutor schedules calls on a bounded pool of OS threads. Threads share the process's address space, so shared mutable state needs synchronization. The GIL's exact behavior depends on Python implementation/build/version; do not assume that a Python-level CPU loop scales across threads in a conventional GIL-enabled CPython build.

## 3. Race conditions and locks
A race condition occurs when the result depends on the timing/interleaving of operations. Even a simple read-modify-write sequence can be unsafe when multiple threads access shared state.

~~~python
from threading import Lock

counter = 0
counter_lock = Lock()

def increment():
    global counter
    with counter_lock:
        counter += 1
~~~

The lock protects the critical section. Keep it small, acquire locks in a consistent order, and never hold a lock while waiting for unrelated network I/O unless the design requires it. A lock can prevent races but can also create deadlocks if acquisition order is inconsistent.

## 4. Processes for CPU-bound work
ProcessPoolExecutor runs tasks in separate processes. Processes have separate address spaces; arguments and results generally need to be serialized and transferred. This avoids sharing Python objects directly but introduces startup, IPC, pickling, and memory costs. Functions and arguments must satisfy the executor's pickling/platform constraints. Use the main guard in scripts that create process pools, especially on platforms that spawn processes.

## 5. asyncio: cooperative concurrency

~~~python
import asyncio

async def fetch_simulated(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"done: {name}"

async def main():
    results = await asyncio.gather(
        fetch_simulated("A", 0.2),
        fetch_simulated("B", 0.1),
    )
    print(results)

asyncio.run(main())
~~~

Calling an async function creates a coroutine object; it does not by itself run the coroutine to completion. asyncio.run starts an event loop for the top-level coroutine. await suspends the current coroutine while an awaitable is pending, allowing the event loop to run other tasks.

The example simulates waiting; it does not perform network I/O. In real applications, use async-compatible clients and drivers. Calling a blocking function directly inside an async handler blocks the event loop and stalls other tasks.

## 6. Structured concurrency and cancellation
On Python 3.11+, asyncio.TaskGroup provides a context-managed task group. The group waits for its tasks and propagates failures in a structured way:

~~~python
import asyncio

async def worker(name):
    await asyncio.sleep(0.1)
    return name

async def main():
    async with asyncio.TaskGroup() as group:
        first = group.create_task(worker("first"))
        second = group.create_task(worker("second"))
    print(first.result(), second.result())

asyncio.run(main())
~~~

Cancellation is part of task lifecycle management. Use try/finally for cleanup and generally allow CancelledError to propagate after cleanup. Swallowing cancellation can break structured concurrency and shutdown behavior.

## 7. Backpressure and bounded work
Creating one task for every item in an unbounded stream can exhaust memory and overwhelm downstream services. Use bounded queues, semaphores, worker pools, or producer/consumer patterns. Apply timeouts and define what happens when work fails or is cancelled.

## 8. Common mistakes
- Assuming async automatically parallelizes CPU work.
- Blocking the event loop with synchronous I/O or long CPU work.
- Sharing mutable state between threads without synchronization.
- Creating unbounded tasks.
- Swallowing cancellation.
- Deadlocking by waiting on work submitted to the same exhausted executor.
- Ignoring process startup and serialization costs.

## 9. Performance and selection
Measure throughput, latency, CPU utilization, memory, and error rate. For a small number of blocking network calls, threads may be simplest. For thousands of concurrent sockets, asyncio can reduce thread overhead if the full stack supports it. For CPU-bound work, processes or native/vectorized code may be better. No model is universally fastest.

## 10. Language comparison
- **C:** threads/processes expose OS-level concurrency primitives; Python adds higher-level executors and async abstractions.
- **Java:** thread pools, virtual threads, and futures have analogous goals; scheduling and runtime details differ.
- **JavaScript:** event-loop concurrency resembles asyncio conceptually, but execution model and APIs differ.
- **PHP:** concurrent execution commonly relies on workers/extensions or external queues; model depends on runtime and deployment.

## 11. Practice lab
1. Run blocking tasks sequentially and with ThreadPoolExecutor.
2. Protect a shared counter with Lock.
3. Run a CPU-bound function in a ProcessPoolExecutor and measure serialization overhead.
4. Convert a simulated I/O workflow to asyncio.
5. Add cancellation, timeout, and bounded concurrency.

**Challenge:** build a concurrent URL metadata checker with bounded workers, per-request timeouts, retry policy, cancellation-safe cleanup, and a report of latency/failure rates. Do not send uncontrolled traffic to public sites.

## Interview check
- Concurrency versus parallelism?
- When threads, processes, or asyncio?
- What is a race condition?
- Why can a blocking call freeze an event loop?
- Why must cancellation generally propagate?

## Further reading
- [asyncio overview](https://docs.python.org/3/library/asyncio.html)
- [Coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html)
- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html)
- [threading](https://docs.python.org/3/library/threading.html)
- [multiprocessing](https://docs.python.org/3/library/multiprocessing.html)

## 13. Line-by-line worked lab: concurrent coroutines

~~~python
import asyncio

async def task(name, delay):
    await asyncio.sleep(delay)
    return name

async def main():
    async with asyncio.TaskGroup() as group:
        first = group.create_task(task("A", 0.2))
        second = group.create_task(task("B", 0.1))
    return first.result(), second.result()

print(asyncio.run(main()))
~~~

1. Import asyncio.
2. async def defines a coroutine function.
3. Calling task creates a coroutine object; it does not by itself run it.
4. await suspends the coroutine while the timer is pending, allowing the event loop to run other tasks.
5. main creates a TaskGroup context that owns both tasks.
6. create_task schedules each coroutine in the group.
7. Exiting the TaskGroup waits for its tasks and propagates failures.
8. result reads each completed task's result.
9. asyncio.run creates/runs/closes the top-level event loop.

The example overlaps waits; it does not execute CPU-bound Python code in parallel.
## Study checkpoint

**Key takeaways**
- Concurrency overlaps tasks; parallelism executes simultaneously.
- Threads share memory, processes isolate address spaces, asyncio cooperatively schedules coroutines.
- Cancellation, backpressure, and synchronization are correctness concerns.

**Flashcards**
- Q: When is asyncio a good fit? A: Many concurrent I/O tasks with async-compatible libraries.
- Q: What is a race condition? A: Outcome depends on timing/interleaving of concurrent operations.
- Q: Why propagate CancelledError? A: Structured task cleanup and shutdown depend on cancellation semantics.

**Mini quiz**
1. Why might threads not speed up a CPU-bound Python loop?
2. What does await do to the current coroutine?
3. Why is unbounded task creation dangerous?


## 14. Worked execution trace: race condition versus protected state

~~~python
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

counter = 0
counter_lock = Lock()


def increment_many(amount):
    global counter
    for _ in range(amount):
        with counter_lock:
            counter += 1


with ThreadPoolExecutor(max_workers=4) as pool:
    futures = [pool.submit(increment_many, 10_000) for _ in range(4)]
    for future in futures:
        future.result()

assert counter == 40_000
~~~

**Why the lock exists:** `counter += 1` is a read-modify-write operation. Conceptually, it reads the current object reference, computes a new integer, and binds the global name to that result. Multiple threads must not interleave the protected update in a way that loses an increment.

**Execution flow**
1. The shared integer binding starts at zero.
2. Four worker calls are submitted to the thread pool.
3. Each worker loops 10,000 times.
4. A worker must acquire `counter_lock` before reading/updating the shared counter.
5. Only one worker at a time enters that critical section.
6. The lock is released when the `with` block exits, including exceptional exits.
7. Calling `future.result()` waits for completion and re-raises worker exceptions.
8. The final assertion checks the expected total.

**Important:** do not use the GIL as an application-level synchronization contract. Interpreter builds and versions differ, and compound operations should be protected explicitly when shared state correctness depends on atomicity.

**Trade-off:** a single lock serializes the updates and can limit throughput. If the task can be redesigned to use per-worker local counters and combine results at the end, that often reduces contention.

**Practice:** remove the lock, run repeated trials, and observe that a race may be timing-dependent. A test that happens to pass once does not prove the unsynchronized version is correct.
