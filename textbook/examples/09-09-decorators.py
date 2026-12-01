from collections.abc import Callable
from functools import lru_cache, wraps
from inspect import signature
from typing import ParamSpec, TypeVar


def announce(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper


@announce
def add(left, right):
    return left + right


assert add(2, 3) == 5


P = ParamSpec("P")
R = TypeVar("R")


def preserve_call(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@preserve_call
def create_user(username: str, active: bool = True) -> str:
    """Create a user record."""
    return f"{username}:{active}"


assert create_user("ada") == "ada:True"
assert create_user.__name__ == "create_user"
assert getattr(create_user, "__wrapped__").__name__ == "create_user"
assert str(signature(create_user)) == "(username: str, active: bool = True) -> str"


# Parameterized decorator: configuration is captured by a closure.
def repeat(times: int):
    def decorate(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result

        return wrapper

    return decorate


repeat_events: list[str] = []


@repeat(3)
def record_event(value: str) -> str:
    repeat_events.append(value)
    return value


assert record_event("saved") == "saved"
assert repeat_events == ["saved", "saved", "saved"]


# Descriptor decorators: property, classmethod, and staticmethod.
class Temperature:
    def __init__(self, celsius: float) -> None:
        self._celsius = celsius

    @property
    def fahrenheit(self) -> float:
        return self._celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, value: float) -> "Temperature":
        return cls((value - 32) * 5 / 9)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        return celsius <= 0


temperature = Temperature.from_fahrenheit(32)
assert temperature.fahrenheit == 32
assert Temperature.is_freezing(0)


# Class decorator registration retains the original class object.
class_registry: dict[str, type] = {}


def register_class(cls):
    class_registry[cls.__name__] = cls
    return cls


@register_class
class CsvExporter:
    pass


assert class_registry["CsvExporter"] is CsvExporter


# Async decorators must await the wrapped coroutine.
def async_trace(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)
        return result

    return wrapper


@async_trace
async def async_add(left: int, right: int) -> int:
    return left + right


# Stateful decorators keep state in a closure.
def count_calls(func):
    calls = 0

    @wraps(func)
    def wrapper(*args, **kwargs):
        nonlocal calls
        calls += 1
        return func(*args, **kwargs)

    wrapper.call_count = lambda: calls  # type: ignore[attr-defined]
    return wrapper


@count_calls
def square(value: int) -> int:
    return value * value


assert square(4) == 16
assert square(5) == 25
assert square.call_count() == 2


# Standard-library caching has explicit state and retention semantics.
@lru_cache(maxsize=2)
def fibonacci(value: int) -> int:
    if value < 2:
        return value
    return fibonacci(value - 1) + fibonacci(value - 2)


assert fibonacci(10) == 55
assert fibonacci.cache_info().hits > 0


# Decorator order is nested: outer(inner(original)).
decoration_events: list[str] = []


def mark(label: str):
    decoration_events.append(f"apply:{label}")

    def decorate(func):
        decoration_events.append(f"decorate:{label}")

        @wraps(func)
        def wrapper():
            decoration_events.append(f"run:{label}")
            return func()

        return wrapper

    return decorate


@mark("outer")
@mark("inner")
def marked_task() -> str:
    decoration_events.append("task")
    return "complete"


assert marked_task() == "complete"
assert decoration_events == [
    "apply:outer",
    "apply:inner",
    "decorate:inner",
    "decorate:outer",
    "run:outer",
    "run:inner",
    "task",
]
