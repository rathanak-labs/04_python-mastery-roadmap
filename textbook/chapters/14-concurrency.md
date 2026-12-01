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

## 12. Line-by-line worked lab: concurrent coroutines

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


## 13. Worked execution trace: race condition versus protected state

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


## 14. The GIL: what it protects and what it does not

In a conventional GIL-enabled CPython build, the **Global Interpreter Lock (GIL)** allows only one thread at a time to execute Python bytecode in an interpreter. It simplifies important parts of CPython's object and memory-management implementation. It does not make a multi-step application operation logically atomic, and it is not a substitute for locks.

~~~text
Thread A ─┐
Thread B ─┼── contend for the GIL ──► one executes Python bytecode at a time
Thread C ─┘

I/O wait or GIL-releasing native work can allow other threads to make progress.
~~~

- Threads can improve throughput for blocking I/O because a waiting thread does not need to occupy the interpreter continuously.
- Some native extensions release the GIL while doing work, so threads can run native computations in parallel.
- A pure-Python CPU-bound loop usually does not scale across threads in a conventional GIL-enabled CPython build.
- The GIL does not protect application invariants across a sequence of operations. Use a Lock, a queue, immutable messages, or another explicit synchronization design.
- Other Python implementations may use different execution strategies. Treat the GIL description as CPython-build-specific, not a universal Python language guarantee.

### Free-threaded CPython

Starting with Python 3.13, CPython offers an optional free-threaded build that can run Python threads without the traditional GIL. It is a separate build configuration, not a guarantee that every Python installation is free-threaded. Extension-module compatibility and performance characteristics matter, and some extensions may re-enable the GIL when imported.

Free-threading does not remove the need for synchronization. It makes true parallel execution of Python threads possible in supported builds, but shared mutable state still needs a correct concurrency design. Do not assume that code made safe only by accidental interpreter behavior is safe on a free-threaded build.

## 15. Executor futures: submission is not completion

An executor separates *submitting work* from *waiting for its result*. submit() returns a Future, which represents a computation that may be pending, running, completed, failed, or cancelled.

~~~python
from concurrent.futures import ThreadPoolExecutor, as_completed


def square(number: int) -> int:
    return number * number


with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(square, value) for value in range(5)]

    for future in as_completed(futures):
        print(future.result())
~~~

The completion order is not guaranteed to match submission order. as_completed() yields futures as they finish. future.result() returns the value or re-raises the exception raised by the worker.

executor.map() is convenient when input-order results are desired. submit() plus futures is more flexible when tasks have different arguments, need individual cancellation attempts, or should be processed as soon as they finish.

~~~text
submit(callable, args)
       │
       ▼
    Future
       │
       ├── pending ──► running ──► finished(result)
       │                    └────► finished(exception)
       └── pending ──────────────► cancelled (if not started)
~~~

Calling Future.cancel() generally cannot stop a call that is already running. It can cancel work that has not started. A running thread needs a cooperative stop mechanism, such as an event checked by the worker. Python does not provide safe forced termination of an arbitrary thread.

## 16. Executor lifecycle, shutdown, and deadlock

Use an executor as a context manager for ordinary bounded work. Leaving the with block shuts down the executor and waits for submitted work to finish. This deterministic lifecycle prevents threads from being abandoned accidentally.

A classic deadlock occurs when a worker in a saturated executor submits another task to the same executor and waits synchronously for it. If every worker is waiting for a task that cannot start until a worker becomes free, no progress is possible.

~~~text
single worker:
  worker A runs
     │
     ├── submits task B to same pool
     │
     └── waits for B.result()
              │
              ▼
        B needs the only worker
              │
              └── worker is occupied waiting: deadlock
~~~

Avoid synchronously waiting inside a worker for work that requires the same exhausted pool. Prefer composing work in the caller, increasing capacity only when justified, or using a dependency-aware design that does not block all workers.

- Keep task functions reasonably coarse-grained; scheduling and serialization are not free.
- Avoid submitting millions of tiny jobs without backpressure.
- Collect and inspect every future so worker exceptions are not silently ignored.
- Do not share a non-thread-safe client or mutable object across workers unless its API explicitly supports that usage.
- Treat executor shutdown as part of application lifecycle, including service shutdown and test teardown.

## 17. Processes, serialization, and start methods

A process pool can execute CPU-bound Python functions on multiple CPU cores. Unlike threads, processes have separate address spaces. Values sent to a worker are generally serialized, transferred, and reconstructed; ordinary mutable Python objects are not magically shared.

~~~text
Parent process
   │
   ├── serialize arguments ──► worker process 1
   │                              │
   │                         compute result
   │                              │
   └── deserialize result ◄── serialize result
~~~

The process startup method differs by operating system and Python version. Code should not rely on inheriting arbitrary parent state. Put process-worker functions at module scope, keep arguments/results picklable, and protect process-pool creation with the main-module guard in executable scripts:

~~~python
from concurrent.futures import ProcessPoolExecutor


def sum_squares(stop: int) -> int:
    return sum(value * value for value in range(stop))


def main() -> None:
    with ProcessPoolExecutor() as executor:
        results = list(executor.map(sum_squares, [100_000, 200_000]))
    print(results)


if __name__ == "__main__":
    main()
~~~

The guard is especially important on platforms using spawn: a child imports the main module to start its worker, and unguarded top-level pool creation can recursively create more processes.

Processes are not automatically faster. For tiny jobs, process startup, pickling, IPC, and result collection may cost more than the computation. Batch work to amortize those costs. Shared memory and manager proxies exist for specialized cases, but they introduce their own synchronization and lifecycle concerns.

## 18. Asyncio scheduling: coroutine, task, and event loop

These terms describe different things:

- A **coroutine function** is declared with async def.
- Calling it creates a **coroutine object**; the body has not run to completion.
- A **Task** wraps a coroutine and schedules it on an event loop.
- The **event loop** runs ready tasks and resumes suspended tasks when their awaited operations become ready.

~~~text
async def fetch():       coroutine function
fetch()                  coroutine object
create_task(fetch())     scheduled Task
await task               wait for its completion/result
~~~

await is a potential suspension point, not a command to create a new thread. When a coroutine awaits an operation that is not ready, it yields control. The event loop can then run another ready task.

A coroutine that never awaits can monopolize the event loop:

~~~python
async def bad_worker() -> None:
    while True:
        do_cpu_work()  # No await: other tasks cannot run on this event loop.
~~~

Move blocking I/O to an async-compatible library, use asyncio.to_thread() for suitable blocking functions, or use a process/native-code strategy for CPU-heavy work. Adding await asyncio.sleep(0) can yield cooperatively in special loops, but it does not turn CPU work into parallel work.

## 19. Cancellation, timeouts, and cleanup

Async cancellation is cooperative. Calling task.cancel() requests that CancelledError be injected at a cancellation point. The coroutine can run cleanup in finally, then should normally let cancellation propagate.

~~~python
import asyncio


async def operation() -> str:
    try:
        await asyncio.sleep(10)
        return "complete"
    finally:
        print("release operation resources")


async def main() -> None:
    try:
        async with asyncio.timeout(0.1):
            await operation()
    except TimeoutError:
        print("operation timed out")


asyncio.run(main())
~~~

asyncio.timeout() cancels the current task scope when the deadline expires and converts the resulting cancellation into TimeoutError outside the context manager. asyncio.wait_for() is another timeout tool, with different details around the awaited task's cancellation and completion.

Do not broadly catch BaseException or swallow CancelledError. If cancellation is caught for a specific reason, perform the required cleanup and re-raise it unless the program deliberately owns and documents a cancellation-suppression policy.

### Cancellation does not necessarily stop a thread

If an async coroutine awaits asyncio.to_thread(blocking_function), cancelling the coroutine does not forcibly terminate the already-running OS thread. The thread may continue until its blocking call returns. Design blocking functions with their own timeout or cooperative stop signal, and do not assume task cancellation kills arbitrary work.

asyncio.shield() can protect an awaitable from cancellation propagation in a narrow situation, but it does not make cleanup magically reliable. Shielded work still needs an owner, a place to retrieve its result/exception, and a shutdown policy.

## 20. Backpressure with a bounded async producer/consumer queue

A semaphore limits simultaneous entry to a region, but creating one task per input still creates one task per input. For a very large or unbounded stream, use a bounded queue and a fixed number of workers so both active work and queued work are controlled.

~~~python
import asyncio


async def bounded_squares(values: list[int], worker_count: int = 3) -> list[int]:
    if worker_count < 1:
        raise ValueError("worker_count must be positive")

    queue: asyncio.Queue[tuple[int, int] | None] = asyncio.Queue(
        maxsize=worker_count * 2
    )
    results: list[int | None] = [None] * len(values)

    async def worker() -> None:
        while True:
            item = await queue.get()
            try:
                if item is None:
                    return
                index, value = item
                await asyncio.sleep(0)  # Stand-in for an async I/O operation.
                results[index] = value * value
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as group:
        for _ in range(worker_count):
            group.create_task(worker())

        for index, value in enumerate(values):
            await queue.put((index, value))  # Blocks when the queue is full.

        await queue.join()

        for _ in range(worker_count):
            await queue.put(None)  # One shutdown sentinel per worker.

    return [value for value in results if value is not None]


assert asyncio.run(bounded_squares([1, 2, 3, 4, 5])) == [1, 4, 9, 16, 25]
~~~

**Why this bounds work:** there are exactly worker_count worker tasks. The queue can hold at most worker_count * 2 waiting items. When it is full, queue.put() suspends the producer until a worker removes an item. This is backpressure: a fast producer cannot grow memory without bound while consumers are slower.

**Important limitation:** this example is intentionally simple and demonstrates a finite batch. A production streaming pipeline must also define how producer errors, worker failures, shutdown, retries, and partial results are handled. The TaskGroup provides structured failure propagation; the application still owns the business policy.

## 21. Choosing primitives: locks, events, queues, semaphores

Use the primitive that matches the coordination problem:

| Primitive | Purpose | Typical use |
|---|---|---|
| Lock | Mutual exclusion | Protect a shared invariant |
| RLock | Re-entrant mutual exclusion | A thread may acquire the same lock recursively |
| Event | Broadcast a one-way state change | Tell workers to stop |
| Condition | Wait until a shared-state predicate is true | Coordinate state transitions |
| Semaphore | Limit concurrent access count | Cap in-flight requests |
| Queue | Transfer work safely between threads | Producer/consumer pipeline |
| asyncio.Lock | Mutual exclusion among tasks on an event loop | Protect task-shared async state |
| asyncio.Queue | Async producer/consumer handoff | Bounded async pipeline |

A threading.Lock and an asyncio.Lock are not interchangeable. A thread lock can block the OS thread that runs the event loop; using it around async waits can freeze the loop. Likewise, asyncio primitives are designed for task coordination on their event loop, not general cross-thread synchronization.

Prefer message passing (queues) or immutable work items when it simplifies ownership. Shared mutable state increases the number of interleavings that must be reasoned about.

## 22. Performance: benchmark the bottleneck, not the syntax

Compare equivalent workloads and measure more than elapsed time:

- Throughput: completed operations per unit time.
- Latency: time for an individual operation, including tail latency.
- CPU utilization: whether computation is actually using available cores.
- Memory: tasks, threads, processes, queued inputs, and result buffers.
- Failure rate: timeouts, retries, cancellations, and worker exceptions.
- Startup and teardown: pool creation, process startup, and shutdown cost.

A fair experiment uses the same inputs, comparable work, warm-up where appropriate, repeated trials, and realistic concurrency limits. Use time.perf_counter() for elapsed-time measurements and timeit for focused microbenchmarks. Do not infer production performance from one tiny synthetic test.

| Workload | First option to evaluate | Why |
|---|---|---|
| Blocking network or file API | Threads | Overlap blocking waits with a simple synchronous API |
| Many async-compatible sockets | asyncio | Efficient cooperative I/O with bounded task management |
| CPU-heavy pure Python | Processes | Multiple interpreter processes can use multiple cores |
| CPU-heavy native/vectorized operation | Native library / vectorization | The implementation may release the GIL or use optimized parallel code |
| Shared state with complex invariants | Redesign ownership or use explicit synchronization | Correctness before throughput |

## 23. Debugging concurrent programs

Concurrency bugs are often timing-sensitive. A test that passes once does not establish correctness.

1. Identify the shared state and who owns it.
2. List every operation that can interleave.
3. Write down the invariant that must always hold.
4. Find the synchronization or message-passing boundary that enforces it.
5. Add timeouts to waits in tests so deadlocks fail visibly.
6. Capture worker exceptions and task failures.
7. Reproduce with barriers/events rather than relying only on sleeps.
8. Check shutdown: every task, future, thread, process, and queue item must have a lifecycle owner.
9. Test cancellation during normal work and during cleanup.
10. Measure after correctness is established.

Avoid using arbitrary sleep() calls as synchronization. They change timing but do not prove that one operation has reached the intended state. Use threading.Event, Barrier, queues, or explicit async coordination.

## 24. Extended labs, interview prompts, flashcards, quiz, and challenge

**Labs**
1. Compare sequential and threaded execution for simulated blocking I/O. Explain why the measured difference is workload-dependent.
2. Use submit() and as_completed() to collect results in completion order; deliberately raise an exception in one worker and show where it is observed.
3. Build a cooperative thread shutdown using threading.Event; explain why a running future cannot simply be force-cancelled.
4. Implement a process-pool workload with a module-level worker and a main guard. Compare tiny tasks with batched tasks.
5. Write an async program that uses TaskGroup, a timeout, and finally cleanup. Test cancellation at multiple await points.
6. Build a bounded async producer/consumer pipeline and test worker failure and producer cancellation.
7. Create a deadlock demonstration with a one-worker executor in a subprocess or isolated test, with a hard timeout so the test suite itself cannot hang.
8. Benchmark one I/O-bound and one CPU-bound workload using sequential, threaded, and process-based approaches.

**Interview prompts**
- What does the GIL do in conventional CPython, and what does it not guarantee?
- Why can I/O-bound threads help even when the GIL exists?
- What is a Future, and when does cancel() fail to stop work?
- Why can waiting on a nested future deadlock an executor?
- What is the difference between a coroutine object and a Task?
- Why does an await expression not imply parallel execution?
- What does structured concurrency provide?
- Why does cancelling to_thread() not kill its worker thread?
- How does a bounded queue create backpressure?
- Why is process-pool work affected by serialization and start methods?

**Flashcards**
- Q: Concurrency vs parallelism? A: Overlapping progress vs simultaneous execution.
- Q: What does the GIL limit in conventional CPython? A: Simultaneous execution of Python bytecode by threads in that build.
- Q: What does a Future represent? A: A pending or completed computation and its result/exception.
- Q: Can Future.cancel() stop a running thread? A: Generally no; it can cancel work that has not started.
- Q: What does await do? A: Suspends the current coroutine when the awaited operation is not ready.
- Q: What is backpressure? A: Slowing or blocking producers when consumers cannot keep up.
- Q: Why use TaskGroup? A: Give related tasks a lexical owner and structured completion/failure behavior.
- Q: Does cancellation of to_thread kill the OS thread? A: No; the blocking function needs its own cooperative stop/timeout design.

**Mini quiz**
1. Why is the GIL not a replacement for a lock around a multi-step invariant?
2. A future is cancelled after its worker starts. What should the caller expect?
3. Why can a process pool be slower than sequential execution for tiny functions?
4. What happens to other tasks when an async coroutine performs long CPU work without awaiting?
5. Why does a bounded queue control memory more directly than creating one task per item behind a semaphore?
6. What coordination primitive would you choose to notify multiple threads that shutdown has begun?
7. What is the key difference between threading.Lock and asyncio.Lock?
8. Why should a concurrency benchmark measure latency and memory as well as throughput?

**Challenge — resilient concurrent metadata pipeline:** build a pipeline that accepts a stream of input records, limits in-flight requests, applies per-item timeouts, retries only transient failures with bounded backoff, records latency and error categories, and shuts down cleanly on cancellation. Provide a thread-based adapter for a blocking client and an asyncio-native implementation. Write down the ownership and cancellation policy for every worker and explain how the design avoids unbounded queues.

**Official references**
- [threading](https://docs.python.org/3/library/threading.html)
- [concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html)
- [multiprocessing](https://docs.python.org/3/library/multiprocessing.html)
- [asyncio tasks and cancellation](https://docs.python.org/3/library/asyncio-task.html)
- [asyncio queues](https://docs.python.org/3/library/asyncio-queue.html)
- [asyncio synchronization primitives](https://docs.python.org/3/library/asyncio-sync.html)
- [Python 3.13 free-threaded Python](https://docs.python.org/3/howto/free-threading-python.html)
