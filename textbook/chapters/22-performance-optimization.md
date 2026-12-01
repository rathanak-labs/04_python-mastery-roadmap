# Chapter 22 — Performance Optimization

**Level:** Advanced · **Prerequisites:** Chapters 01–21 · **Python:** 3.11+

## Learning outcomes
Use measurement rather than intuition, distinguish algorithmic and constant-factor costs, profile CPU and memory, reduce unnecessary work, and explain the trade-offs of caching, vectorization, and concurrency.

## 1. The rule: measure before optimizing
Performance optimization changes code to improve a measurable property: latency, throughput, memory, startup time, or infrastructure cost. Optimizing without measurement can make code more complex while improving nothing.

A disciplined cycle:
1. Define the metric and target.
2. Choose a representative workload.
3. Record a baseline.
4. Profile to locate the bottleneck.
5. Change one thing.
6. Rerun the same workload.
7. Check correctness and memory as well as speed.

## 2. Algorithmic complexity first
An O(n²) algorithm may become unusable as n grows even if its inner loop is micro-optimized. Replacing repeated list membership with a set can change the growth behavior:

~~~python
def duplicates_with_list(values):
    seen = []
    duplicates = []
    for value in values:
        if value in seen:
            duplicates.append(value)
        else:
            seen.append(value)
    return duplicates

def duplicates_with_set(values):
    seen = set()
    duplicates = []
    for value in values:
        if value in seen:
            duplicates.append(value)
        else:
            seen.add(value)
    return duplicates
~~~

The list approach performs a growing linear scan for each new value and can take O(n²) time. The set approach is average O(n) total time under normal hash assumptions, with O(n) auxiliary memory. It also requires hashable values and has different worst-case considerations.

## 3. Microbenchmark with timeit
Use timeit for small, controlled snippets:

~~~python
from timeit import timeit

values = list(range(10_000))
list_time = timeit(lambda: 9_999 in values, number=1_000)
set_values = set(values)
set_time = timeit(lambda: 9_999 in set_values, number=1_000)

print(list_time, set_time)
~~~

This benchmark deliberately builds the set outside the timed lookup. If set construction is part of the real workload, include it in a separate measurement. Do not compare unlike workloads.

## 4. Profiling
A profiler identifies where time is spent across a realistic run. Deterministic profilers such as cProfile collect call statistics; sampling profilers periodically inspect execution and can have different overhead characteristics. Profile the whole workflow before optimizing one function.

For memory, use tracemalloc for Python allocation tracing and measure process-level memory when native extensions or external buffers matter. Python object allocation metrics are not always equal to resident memory.

## 5. Common optimization techniques
- Choose a better algorithm/data structure.
- Avoid repeated work and unnecessary conversions.
- Stream data rather than materializing everything.
- Batch database/network operations.
- Use vectorized NumPy/pandas operations for appropriate numeric workloads.
- Cache expensive pure results when keys and invalidation are well understood.
- Reduce serialization and copying.
- Use concurrency for waiting workloads and parallel/native computation when suitable.

## 6. Caching is a trade-off
Caching exchanges memory and invalidation complexity for lower repeated computation. Ask:
- What is the cache key?
- Can the result change?
- How is it invalidated?
- Is stale data acceptable?
- Is cache size bounded?
- Are concurrent updates safe?
- Does caching duplicate data already cached elsewhere?

An unbounded cache can turn a speed improvement into a memory incident. Cache only after profiling shows repeated expensive work.

## 7. CPython-specific considerations
CPython executes bytecode and has interpreter dispatch overhead. Built-ins and native extensions can perform loops in optimized C code. This is one reason a vectorized operation may outperform a Python loop. However, conversion costs and memory allocation can erase the benefit for small inputs. Measure the end-to-end path.

Do not rely on undocumented object interning, bytecode instruction sequences, or allocator details for correctness.

## 8. Common mistakes
- Optimizing code before profiling.
- Benchmarking tiny inputs unlike production.
- Including setup in one benchmark but not another.
- Ignoring warm-up, system noise, and repeated-run variance.
- Making an unbounded cache.
- Improving CPU time while increasing memory or tail latency.
- Assuming async improves CPU-bound work.
- Rewriting clear Python in C before measuring whether the boundary is the bottleneck.

## 9. Best practices and reporting
Record environment, Python version/build, dependencies, hardware, workload, sample size, and repeated measurements. Compare distributions, not only one best run. Preserve tests and validate outputs. A performance report should include the original bottleneck, change, measured effect, memory impact, and remaining limitations.

Use timeit for small snippets and profiling for application call paths. Do not use timeit as a substitute for end-to-end load testing.

## 10. When to use / when not to use
Optimize when a measured requirement is not met or infrastructure cost is material. Do not optimize code that is already fast enough if the change makes it harder to maintain. Avoid premature caching and custom algorithms when standard-library implementations are adequate.

## 11. Language comparison
- **C:** compiled native loops can reduce interpreter overhead but add memory-safety and build complexity.
- **Java:** JIT compilation can optimize hot code dynamically; CPython has a different execution model.
- **JavaScript:** JIT engines optimize hot paths; benchmark behavior is runtime-dependent.
- **PHP:** OPcache and runtime optimizations affect PHP performance; compare workloads rather than language stereotypes.

## 12. Practice lab
1. Profile a deliberately slow script.
2. Improve its algorithmic complexity.
3. Measure before and after using the same data.
4. Measure peak memory and explain any trade-off.
5. Add a benchmark script that does not run as part of ordinary unit tests.

**Challenge:** optimize a data import pipeline. Set targets for throughput and memory, profile CPU and I/O, reduce unnecessary allocations, and produce a reproducible performance report.

## Interview check
- Profiling versus benchmarking?
- Why algorithmic complexity first?
- What trade-offs does caching introduce?
- Why can vectorization be faster?
- Why must benchmarks use representative workloads?

## Further reading
- [timeit](https://docs.python.org/3/library/timeit.html)
- [Python profiling](https://docs.python.org/3/library/profile.html)
- [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
- [Python performance tips](https://docs.python.org/3/faq/programming.html#what-are-some-tips-for-optimizing-python-code)

## 13. Line-by-line worked lab: benchmark the same operation

~~~python
from timeit import timeit

values = list(range(10_000))
lookup_set = set(values)

list_seconds = timeit(
    lambda: 9_999 in values,
    number=1_000,
)
set_seconds = timeit(
    lambda: 9_999 in lookup_set,
    number=1_000,
)
print(list_seconds, set_seconds)
~~~

1. Import timeit for repeated measurement of a small operation.
2. Construct the input list outside the timed expression.
3. Construct the set once, also outside the timed lookup.
4. timeit runs the list-membership expression 1,000 times.
5. It runs the set-membership expression the same number of times.
6. Print the observed durations.

This compares lookup-only cost. If your application rebuilds the set for every query, include that construction in a separate end-to-end benchmark. Record Python version, hardware, and repetitions; never present one machine's result as a universal guarantee.
## Study checkpoint

**Key takeaways**
- Profile representative workloads before optimizing.
- Algorithmic improvements often matter more than micro-optimizations.
- Caching, vectorization, and concurrency all introduce trade-offs.

**Flashcards**
- Q: What does timeit measure well? A: Small controlled code snippets.
- Q: What does profiling show? A: Where execution time is spent across a workload.
- Q: What is cache invalidation? A: Keeping cached results correct as source data changes.

**Mini quiz**
1. Why benchmark equivalent workloads?
2. What memory cost can an unbounded cache introduce?
3. Why may a vectorized operation lose on a tiny input?

## 14. Production-oriented worked lab: profile CPU time and Python allocations

A benchmark tells you how long a workload took; a profiler helps locate the work. Memory tracing answers a different question from CPU profiling, so measure them separately.

~~~python
import cProfile
import pstats
import tracemalloc


def build_report(rows: int) -> list[dict[str, int]]:
    return [{"value": number, "square": number * number} for number in range(rows)]


if __name__ == "__main__":
    profiler = cProfile.Profile()
    profiler.enable()
    report = build_report(100_000)
    profiler.disable()
    pstats.Stats(profiler).sort_stats("cumulative").print_stats(10)

    tracemalloc.start()
    second_report = build_report(100_000)
    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(len(report), len(second_report))
    print(f"current={current_bytes:,} bytes; peak={peak_bytes:,} bytes")
~~~

Execution walkthrough:
1. build_report creates a representative list of dictionaries; the workload intentionally allocates many Python objects.
2. cProfile records function-call timing while the workload runs.
3. sort_stats("cumulative") ranks functions by time including calls they make; print_stats(10) limits the displayed report.
4. tracemalloc starts a separate allocation-tracing session for a second run.
5. get_traced_memory returns currently traced and peak traced Python allocation sizes.
6. stop ends tracing so it does not add overhead to later application work.

Run the same workload and environment before and after a change. tracemalloc does not measure every native allocation or equal process resident memory. For large production systems, combine Python allocation tracing with process/container memory metrics and an end-to-end load test. Profiling adds overhead, so do not treat profiled timings as ordinary production latency.



## 15. Define the performance contract

“Make it faster” is not a complete requirement. Define which quantity matters and under what workload:
- **Latency:** time for one operation, often reported as median and tail percentiles such as p95/p99.
- **Throughput:** completed operations per unit time.
- **Memory:** peak and steady-state memory, including native allocations where relevant.
- **Startup time:** time until the service or command is ready.
- **Cost:** compute, storage, network, or energy required for a defined amount of work.

These metrics can conflict. Batching may improve throughput but increase latency for the first item. A cache may reduce CPU time but increase memory. Parallel requests may increase throughput while worsening tail latency due to contention.

Write a measurable objective, for example: “Process 500,000 records in under 30 seconds while staying below 1 GiB peak resident memory on the designated runner.” The values must come from the actual product requirement, not an arbitrary optimization target.

## 16. Complexity analysis and cost models

Big O describes growth as input size increases; it does not predict exact wall-clock time. A useful practical model includes:
- Number of operations and their growth rate.
- Constant factors and interpreter/native-call overhead.
- Allocation, copying, and garbage collection.
- Cache locality and memory bandwidth.
- I/O latency and network round trips.
- Contention and scheduling.

An O(n log n) algorithm can lose to an O(n²) algorithm on tiny inputs because constants and setup costs matter. At larger inputs, growth often dominates. Benchmark at several representative sizes to reveal the crossover.

When analyzing a loop, count the operation inside it. A loop with constant-time dictionary lookups is usually linear under normal hash assumptions. A loop that performs a linear list membership test each iteration can become quadratic. Nested loops are not automatically O(n²) if their bounds are independent or shrink; state the assumptions.

## 17. Benchmark design: repeatability and statistics

A benchmark is an experiment. Control the variables that affect its result:
- Use the same input and equivalent work for each candidate.
- Separate setup from the timed operation when setup is not part of the real task.
- Include setup when it is part of the production path.
- Run multiple repetitions and inspect the spread.
- Avoid competing CPU-heavy processes and unstable external services.
- Record interpreter version, build, dependency versions, hardware, and OS.
- Benchmark both realistic and boundary-size inputs.

For small snippets, `timeit.repeat` can return repeated measurements. Do not simply report the minimum as “the performance”; it is a lower-bound observation under that run's conditions. Compare distributions or robust summaries and state the measurement method.

For application performance, prefer an end-to-end benchmark or load test that includes parsing, database calls, serialization, and network behavior as appropriate. A microbenchmark of one helper may not matter if the real bottleneck is a remote service.

## 18. Profiling CPU time

Use `cProfile` to locate expensive call paths:

```bash
python -m cProfile -o profile.out your_script.py
python -m pstats profile.out
```

Sort by cumulative time to find functions whose own work and child calls dominate. Sort by internal time to find functions spending time in their own bodies. A function with high call count but tiny per-call cost may be worth batching; a function with high cumulative time may simply be the caller of a slow dependency.

Profilers add overhead and can change relative costs. Use them to locate hotspots, then validate changes with unprofiled measurements. Sampling profilers can be useful for long-running services because they periodically sample stacks rather than instrumenting every call.

## 19. Memory profiling: allocations are not resident memory

`tracemalloc` traces Python memory allocations made after tracing starts. It can compare snapshots and show where traced allocations originate. It does not necessarily capture all memory allocated by native extensions, memory-mapped files, GPU buffers, or other processes.

Process RSS (resident set size) answers a different question: how much physical memory is resident for the process. Container metrics add another operational view. Use the measurement that matches the failure mode.

For allocation growth, compare snapshots around a repeated operation. For peak memory, start tracing before the workload and read the peak. Remember that allocator arenas may remain reserved after Python objects are freed, so RSS may not fall immediately.

## 20. Reduce allocations and data movement

Python code can spend substantial time creating temporary objects or copying data. Consider:
- Iterate over a file or generator instead of reading every row into a list.
- Avoid converting the same data representation repeatedly.
- Use `str.join` for assembling many strings rather than repeated concatenation in a loop.
- Use `bytearray` or buffered I/O for repeated binary accumulation.
- Batch database writes and network requests when semantics allow.
- Pass views or slices where the library guarantees safe sharing, but understand aliasing.
- Avoid building intermediate dictionaries/lists when a direct aggregation is clear.

Streaming reduces peak memory when downstream processing can consume items incrementally. It does not necessarily reduce total CPU work, and it may make repeated passes impossible. Choose the data flow that matches the algorithm.

## 21. Vectorization and native extensions

A Python loop pays interpreter dispatch and dynamic object-operation costs for each iteration. NumPy and pandas can move many operations into compiled native loops over contiguous or otherwise optimized arrays. This often improves throughput for large numeric workloads.

But vectorization can create large temporary arrays and convert data between representations. For small inputs, setup and allocation may cost more than a simple loop. For custom operations, a vectorized expression may be less readable or less memory-efficient than a streaming implementation.

Measure the full pipeline, including conversion, allocation, and output materialization. Do not vectorize merely to remove every Python loop; use it when the data model and operation fit.

## 22. Caching: correctness before speed

A cache is correct only if the cache key identifies every input that affects the result and invalidation handles changes to those inputs.

```python
from functools import lru_cache


@lru_cache(maxsize=256)
def normalized_country_code(value: str) -> str:
    return value.strip().upper()
```

This is safe as a simple example because the function is deterministic and its output depends only on the string argument. A cache around a database lookup may become stale when the underlying row changes. A cache around a function reading environment variables or current time is not pure unless those values are included in the key.

Consider:
- Maximum size and eviction behavior.
- Cache stampedes when many requests miss simultaneously.
- Per-process versus shared cache scope.
- Thread-safety and duplicate computation.
- TTL and invalidation consistency.
- Sensitive data retention and privacy.

A bounded cache controls one dimension of memory growth but does not solve stale-data semantics. Cache only after measurement demonstrates repeated expensive work.

## 23. Concurrency, parallelism, and performance

Concurrency is useful when tasks wait on I/O or can make progress independently. Parallelism can reduce CPU time when work executes simultaneously on multiple cores or in native code that releases the GIL. Conventional CPython's GIL affects Python bytecode execution in standard builds; free-threaded builds and native libraries have different behavior and constraints.

Choose based on the workload:
- I/O-bound: asyncio or threads can overlap waiting.
- CPU-bound Python code: consider multiprocessing or an appropriate native/vectorized implementation.
- Large numeric operations: libraries may execute native parallel kernels.
- Many tiny tasks: scheduling and serialization overhead can exceed the work itself.

Measure queueing, serialization, process startup, synchronization, and tail latency—not just the compute kernel. More workers do not guarantee more throughput.

## 24. Database and network performance

Application bottlenecks often come from round trips rather than Python execution:
- Replace N+1 database queries with joins, prefetching, or batching.
- Select only required columns.
- Use indexes that match query predicates and ordering.
- Reuse HTTP connections when the client supports it.
- Set timeouts and bounded concurrency.
- Compress or batch payloads only when CPU/network trade-offs justify it.
- Cache stable remote data with an explicit freshness policy.

A faster local function cannot compensate for an architecture that makes thousands of serial network requests. Profile the complete request path and distinguish application time from dependency latency.

## 25. Benchmarking and regression tests

Keep performance tests separate from ordinary unit tests when machine variability makes strict timing assertions flaky. Unit tests should protect correctness and algorithmic invariants. A dedicated benchmark suite can:
- Generate stable representative datasets.
- Warm up or initialize required resources consistently.
- Repeat measurements and record metadata.
- Compare against a baseline with a justified tolerance.
- Track memory and throughput alongside latency.
- Run on controlled hardware for release decisions.

Avoid brittle tests such as “must finish in exactly 20 ms” on a shared CI runner. For algorithmic regression, test scaling behavior or operation counts where possible. A benchmark regression is a signal to investigate, not always proof of a code defect.

## 26. Optimization execution trace and memory visualization

```text
Production symptom
       |
       v
Define metric + workload
       |
       v
Measure baseline
       |
       v
Profile CPU / memory / I/O
       |
       v
Identify dominant cost
       |
       v
Change one cause
       |
       v
Run correctness tests
       |
       v
Repeat benchmark + memory test
       |
       v
Document result and limitations
```

A list comprehension allocates a list and references to its elements. A generator expression creates a generator object and produces items as consumed. Streaming can reduce the number of simultaneously live objects:

```text
Materialized:
source ---> [item, item, item, ...] ---> consumer

Streaming:
source ---> generator ---> consumer
                 |
                 +--> produce one item at a time
```

The generator still has state and may retain references to its current source/iterator. Streaming reduces peak retention only if downstream consumers also avoid collecting all results.

## 27. Practice progression

1. **Beginner:** compare list and set membership at multiple input sizes.
2. **Easy:** use `timeit.repeat` and report median and range.
3. **Intermediate:** profile a script and identify cumulative-time hotspots.
4. **Advanced:** use tracemalloc snapshots to locate retained allocations.
5. **Interview:** explain why a vectorized solution may be slower for small inputs.
6. **Real-world project:** optimize an import pipeline against explicit throughput and peak-memory targets; include database batching and a reproducible benchmark report.

## 28. Interview prompts, flashcards, mini quiz, and challenge

**Interview prompts**
- Explain the difference between latency, throughput, and tail latency.
- Why is Big O not a wall-clock prediction?
- What does cumulative time mean in cProfile?
- What does tracemalloc miss?
- When can vectorization increase memory use?
- How do you design a benchmark that is representative?
- Why can adding worker processes reduce performance?

**Flashcards**
- Q: What is p99 latency? A: A latency threshold at or below which 99% of measured requests complete.
- Q: What is a hotspot? A: A part of the workload responsible for a significant share of cost.
- Q: What does RSS measure? A: Resident physical memory associated with a process.
- Q: Why bound a cache? A: To limit memory growth from retained entries.
- Q: What is a cache stampede? A: Many concurrent misses trigger duplicate expensive work for the same key.

**Mini quiz**
1. Why measure the same workload before and after a change?
2. When should set construction be included in a membership benchmark?
3. Why can tracemalloc and RSS tell different stories?
4. Why might multiprocessing hurt a workload made of tiny tasks?
5. What correctness questions must be answered before caching?

**Challenge: performance engineering report**

Choose a real but safe workload. Define latency/throughput/memory targets. Record a baseline. Profile CPU and memory. Identify one algorithmic or I/O bottleneck. Implement one change, preserve behavior with tests, and rerun the same workload. Report environment, sample size, repeated results, memory effect, and remaining trade-offs. Include one optimization you rejected because it increased complexity without meaningful improvement.

## Official documentation

- [timeit](https://docs.python.org/3/library/timeit.html)
- [cProfile and profile](https://docs.python.org/3/library/profile.html)
- [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
- [functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [Python FAQ: optimization tips](https://docs.python.org/3/faq/programming.html#what-are-some-tips-for-optimizing-python-code)
- [Python concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html)
