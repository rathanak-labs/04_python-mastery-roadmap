from itertools import chain, islice, takewhile


def running_totals(values):
    total = 0
    for value in values:
        total += value
        yield total


assert list(running_totals([2, 3, 5])) == [2, 5, 10]


# Iterator identity and independent traversal state.
values = [10, 20, 30]
left = iter(values)
right = iter(values)
assert next(left) == 10
assert next(left) == 20
assert next(right) == 10

shared = iter(values)
alias = shared
assert next(shared) == 10
assert next(alias) == 20
assert alias is shared


# A custom iterator is stateful and remains exhausted.
class Countdown:
    def __init__(self, start: int) -> None:
        self.current = start

    def __iter__(self) -> "Countdown":
        return self

    def __next__(self) -> int:
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value


countdown = Countdown(3)
assert list(countdown) == [3, 2, 1]
assert list(countdown) == []


# Generator return values are carried by StopIteration.
def child():
    yield "one"
    return "complete"


child_stream = child()
assert next(child_stream) == "one"
try:
    next(child_stream)
except StopIteration as finished:
    assert finished.value == "complete"
else:
    raise AssertionError("generator should be exhausted")


# yield from forwards yielded values and captures the subgenerator's return.
def parent():
    result = yield from child()
    yield result


assert list(parent()) == ["one", "complete"]


# send() supplies a value to the suspended yield expression.
def echo():
    received = yield "ready"
    yield received


echo_stream = echo()
assert next(echo_stream) == "ready"
assert echo_stream.send("hello") == "hello"


# close() runs generator cleanup.
cleanup_events: list[str] = []


def resource_stream():
    try:
        yield "resource acquired"
        yield "resource in use"
    finally:
        cleanup_events.append("released")


resource = resource_stream()
assert next(resource) == "resource acquired"
resource.close()
assert cleanup_events == ["released"]


# itertools provides bounded, lazy composition helpers.

chained = chain([1, 2], (3, 4))
assert list(islice(chained, 3)) == [1, 2, 3]
assert list(takewhile(lambda value: value < 4, [1, 2, 3, 4, 1])) == [1, 2, 3]


# A generator expression is lazy; only requested values are produced.
produced: list[int] = []


def source():
    for value in range(5):
        produced.append(value)
        yield value


lazy_values = (value * 2 for value in source())
assert produced == []
assert next(lazy_values) == 0
assert produced == [0]
assert next(lazy_values) == 2
assert produced == [0, 1]
