from timeit import timeit


def membership_with_list(values, target):
    return target in values


def membership_with_set(values, target):
    return target in set(values)


values = list(range(10_000))
print("list lookup:", timeit(lambda: membership_with_list(values, 9_999), number=1_000))
print("set build + lookup:", timeit(lambda: membership_with_set(values, 9_999), number=1_000))
# For repeated queries, build the set once; benchmark the actual workload.
