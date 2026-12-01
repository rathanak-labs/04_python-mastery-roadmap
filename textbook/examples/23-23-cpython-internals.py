"""Runnable CPython introspection and object-lifetime demonstrations.

The exact bytecode, object sizes, allocation counts, and refcount behavior
depend on the Python implementation, version, build, and platform.
"""
import dis
import gc
import platform
import sys
import tracemalloc
import weakref
from collections.abc import Callable


def make_multiplier(factor: int) -> Callable[[int], int]:
    """Return a function that retains the factor binding in a closure."""

    def multiply(value: int) -> int:
        return value * factor

    return multiply


class Node:
    """Small reference-cycle example; instances support weak references."""

    def __init__(self) -> None:
        self.peer: Node | None = None


def make_unreachable_cycle() -> tuple[weakref.ReferenceType[Node], weakref.ReferenceType[Node]]:
    left = Node()
    right = Node()
    left.peer = right
    right.peer = left
    return weakref.ref(left), weakref.ref(right)


def inspect_function() -> None:
    multiplier = make_multiplier(3)
    assert multiplier(10) == 30
    assert multiplier.__closure__ is not None

    print("function:", multiplier.__name__)
    print("code names:", multiplier.__code__.co_varnames)
    print("closure value:", multiplier.__closure__[0].cell_contents)
    print("first bytecode instructions:")
    dis.dis(multiplier)


def demonstrate_bindings() -> None:
    first = [1, 2]
    alias = first
    first = [3, 4]
    alias.append(5)

    assert first == [3, 4]
    assert alias == [1, 2, 5]
    print("rebound name:", first)
    print("mutated shared object:", alias)
    print("same object after rebinding:", first is alias)


def demonstrate_cycle_collection() -> None:
    left_ref, right_ref = make_unreachable_cycle()
    assert left_ref() is not None
    assert right_ref() is not None

    collected = gc.collect()
    assert left_ref() is None
    assert right_ref() is None
    print("cyclic objects collected:", collected)


def demonstrate_traced_allocations() -> None:
    tracemalloc.start()
    values = [{"number": number} for number in range(5_000)]
    snapshot = tracemalloc.take_snapshot()
    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    top_stats = snapshot.statistics("lineno")[:3]

    print("retained list length:", len(values))
    print(f"traced current={current_bytes:,}; peak={peak_bytes:,} bytes")
    for statistic in top_stats:
        print(statistic)

    del values
    tracemalloc.stop()


def main() -> None:
    print("implementation:", platform.python_implementation())
    print("version:", sys.version.split()[0])
    print("shallow size of empty list:", sys.getsizeof([]))
    print("GC generation stats:", gc.get_stats())

    demonstrate_bindings()
    inspect_function()
    demonstrate_cycle_collection()
    demonstrate_traced_allocations()
    print("CPython internals examples passed")


if __name__ == "__main__":
    main()
