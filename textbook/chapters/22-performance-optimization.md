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

