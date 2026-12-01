"""Small installable example library for the intermediate exercises."""
from collections import Counter
from collections.abc import Iterable


def count_names(names: Iterable[str]) -> dict[str, int]:
    """Count non-empty names case-insensitively, preserving first-seen key order."""
    counts: Counter[str] = Counter()
    for name in names:
        normalized = name.strip().casefold()
        if normalized:
            counts[normalized] += 1
    return dict(counts)


__all__ = ["count_names"]
