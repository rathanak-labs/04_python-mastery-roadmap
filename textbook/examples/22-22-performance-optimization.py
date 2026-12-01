"""Runnable performance experiments for Chapter 22.

No third-party dependencies are required. Timings are observations, not
portable performance guarantees.
"""
import cProfile
import pstats
import tracemalloc
from functools import lru_cache
from timeit import repeat


def membership_with_list(values: list[int], target: int) -> bool:
    return target in values


def membership_with_set(values: set[int], target: int) -> bool:
    return target in values


def duplicates_with_list(values: list[int]) -> list[int]:
    seen: list[int] = []
    duplicates: list[int] = []
    for value in values:
        if value in seen:
            duplicates.append(value)
        else:
            seen.append(value)
    return duplicates


def duplicates_with_set(values: list[int]) -> list[int]:
    seen: set[int] = set()
    duplicates: list[int] = []
    for value in values:
        if value in seen:
            duplicates.append(value)
        else:
            seen.add(value)
    return duplicates


@lru_cache(maxsize=128)
def cached_square(value: int) -> int:
    return value * value


def build_records(rows: int) -> list[dict[str, int]]:
    return [{"value": number, "square": number * number} for number in range(rows)]


def main() -> None:
    values = list(range(10_000))
    lookup_set = set(values)
    target = 9_999

    list_samples = repeat(
        lambda: membership_with_list(values, target),
        number=1_000,
        repeat=5,
    )
    set_samples = repeat(
        lambda: membership_with_set(lookup_set, target),
        number=1_000,
        repeat=5,
    )
    print(f"list lookup samples (1000 calls): {[round(x, 6) for x in list_samples]}")
    print(f"set lookup samples (1000 calls): {[round(x, 6) for x in set_samples]}")

    sample = [1, 2, 1, 3, 2, 4]
    assert duplicates_with_list(sample) == duplicates_with_set(sample) == [1, 2]
    assert cached_square(12) == 144
    assert cached_square(12) == 144
    assert cached_square.cache_info().hits >= 1

    profiler = cProfile.Profile()
    profiler.enable()
    records = build_records(10_000)
    profiler.disable()
    assert len(records) == 10_000
    pstats.Stats(profiler).sort_stats("cumulative").print_stats(5)

    tracemalloc.start()
    measured_records = build_records(10_000)
    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(measured_records) == 10_000
    assert peak_bytes >= current_bytes > 0
    print(f"traced current={current_bytes:,} bytes; peak={peak_bytes:,} bytes")
    print("performance examples passed")


if __name__ == "__main__":
    main()
