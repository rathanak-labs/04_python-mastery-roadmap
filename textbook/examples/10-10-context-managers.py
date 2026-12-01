import asyncio
from collections.abc import AsyncIterator
from contextlib import (
    ExitStack,
    asynccontextmanager,
    closing,
    contextmanager,
    nullcontext,
    suppress,
)
from typing import Literal


@contextmanager
def managed_value(value):
    print("acquire")
    try:
        yield value
    finally:
        print("release")


with managed_value("resource") as resource:
    assert resource == "resource"



# A class-based manager receives exception details and does not suppress them.
class RecordingScope:
    def __init__(self, events: list[str]) -> None:
        self.events = events

    def __enter__(self) -> "RecordingScope":
        self.events.append("enter")
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> Literal[False]:
        if exc_type is None:
            self.events.append("exit:success")
        else:
            self.events.append(f"exit:{exc_type.__name__}")
        return False


scope_events: list[str] = []
with RecordingScope(scope_events):
    scope_events.append("body")
assert scope_events == ["enter", "body", "exit:success"]


# A body exception reaches __exit__; returning False propagates it.
scope_events = []
try:
    with RecordingScope(scope_events):
        raise ValueError("invalid")
except ValueError:
    scope_events.append("caught")
assert scope_events == ["enter", "exit:ValueError", "caught"]


# Entry order is left-to-right and exit order is right-to-left.
order: list[str] = []


class OrderedScope:
    def __init__(self, label: str) -> None:
        self.label = label

    def __enter__(self) -> "OrderedScope":
        order.append(f"enter:{self.label}")
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> Literal[False]:
        order.append(f"exit:{self.label}")
        return False


with OrderedScope("first"), OrderedScope("second"):
    order.append("body")
assert order == [
    "enter:first",
    "enter:second",
    "body",
    "exit:second",
    "exit:first",
]


# Suppress only the explicitly expected exception.
with suppress(ZeroDivisionError):
    _ = 1 / 0


# closing() adapts an object that exposes close() but no context protocol.
class LegacyResource:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


legacy = LegacyResource()
with closing(legacy) as resource:
    assert resource is legacy
assert legacy.closed


# nullcontext makes an optional resource path share one with block.
optional_resource = None
manager = nullcontext(optional_resource)
with manager as resource:
    assert resource is None


# ExitStack unwinds a dynamically acquired sequence in reverse order.
stack_events: list[str] = []


class StackScope:
    def __init__(self, label: str) -> None:
        self.label = label

    def __enter__(self) -> str:
        stack_events.append(f"enter:{self.label}")
        return self.label

    def __exit__(self, exc_type, exc_value, traceback) -> Literal[False]:
        stack_events.append(f"exit:{self.label}")
        return False


with ExitStack() as stack:
    names = [
        stack.enter_context(StackScope("alpha")),
        stack.enter_context(StackScope("beta")),
        stack.enter_context(StackScope("gamma")),
    ]
    assert names == ["alpha", "beta", "gamma"]

assert stack_events == [
    "enter:alpha",
    "enter:beta",
    "enter:gamma",
    "exit:gamma",
    "exit:beta",
    "exit:alpha",
]


# If a later acquisition fails, previously entered resources still exit.
stack_events = []
try:
    with ExitStack() as stack:
        stack.enter_context(StackScope("acquired"))
        raise RuntimeError("later setup failed")
except RuntimeError:
    pass
assert stack_events == ["enter:acquired", "exit:acquired"]


# A generator-based manager receives the body exception at yield.
generator_events: list[str] = []


@contextmanager
def generator_scope():
    generator_events.append("setup")
    try:
        yield "value"
    except ValueError:
        generator_events.append("handled-then-reraise")
        raise
    finally:
        generator_events.append("cleanup")


try:
    with generator_scope() as value:
        assert value == "value"
        raise ValueError("body failed")
except ValueError:
    generator_events.append("caught-outside")

assert generator_events == [
    "setup",
    "handled-then-reraise",
    "cleanup",
    "caught-outside",
]


# Asynchronous context managers await setup and cleanup.
async_events: list[str] = []


@asynccontextmanager
async def async_scope() -> AsyncIterator[str]:
    async_events.append("async-enter")
    try:
        yield "async-value"
    finally:
        async_events.append("async-exit")


async def use_async_scope() -> str:
    async with async_scope() as value:
        async_events.append("async-body")
        return value


assert asyncio.run(use_async_scope()) == "async-value"
assert async_events == ["async-enter", "async-body", "async-exit"]
