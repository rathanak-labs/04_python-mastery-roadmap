from typing import Generic, Protocol


class HasPrice(Protocol):
    price: float


def total_price(items: list[HasPrice]) -> float:
    return sum(item.price for item in items)


class Product:
    def __init__(self, price: float) -> None:
        self.price = price


assert total_price([Product(2.5), Product(3.0)]) == 5.5


from collections.abc import Callable
from typing import (
    Any,
    Literal,
    NewType,
    NotRequired,
    ParamSpec,
    Protocol,
    TypedDict,
    TypeGuard,
    TypeVar,
    overload,
)
from functools import wraps


# Any allows unchecked operations; object requires explicit narrowing.
def describe_unknown(value: object) -> str:
    if isinstance(value, str):
        return value.upper()
    return repr(value)


assert describe_unknown("hello") == "HELLO"
assert describe_unknown(42) == "42"


# Callable describes a callback's accepted arguments and result.
def apply_twice(operation: Callable[[int], int], value: int) -> int:
    return operation(operation(value))


assert apply_twice(lambda number: number + 1, 3) == 5


# TypedDict describes a static dictionary shape, not runtime validation.
class UserPayload(TypedDict):
    user_id: int
    name: str
    nickname: NotRequired[str]


payload: UserPayload = {"user_id": 7, "name": "Ada"}
assert payload["user_id"] == 7


# NewType distinguishes domain identifiers to static tools.
UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)

user_id = UserId(10)
assert user_id == 10
assert type(user_id) is int


# Generic classes preserve the value type across their API.
T = TypeVar("T")


class Box(Generic[T]):
    def __init__(self, value: T) -> None:
        self.value = value

    def get(self) -> T:
        return self.value


integer_box = Box(12)
string_box = Box("typed")
assert integer_box.get() == 12
assert string_box.get() == "typed"


# ParamSpec preserves the wrapped function's parameter and return types.
P = ParamSpec("P")
R = TypeVar("R")


def trace_call(function: Callable[P, R]) -> Callable[P, R]:
    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return function(*args, **kwargs)

    return wrapper


@trace_call
def combine(prefix: str, count: int) -> str:
    return prefix * count


assert combine("x", 3) == "xxx"


# Overloads describe call relationships; one implementation runs.
@overload
def normalize(value: str) -> str: ...


@overload
def normalize(value: bytes) -> str: ...


def normalize(value: str | bytes) -> str:
    if isinstance(value, bytes):
        value = value.decode("utf-8")
    return value.strip().lower()


assert normalize(" ADA ") == "ada"
assert normalize(b" ADA ") == "ada"


# TypeGuard narrows after a predicate that genuinely checks every item.
def is_string_list(value: list[object]) -> TypeGuard[list[str]]:
    return all(isinstance(item, str) for item in value)


candidate: list[object] = ["one", "two"]
if is_string_list(candidate):
    assert [item.upper() for item in candidate] == ["ONE", "TWO"]

assert not is_string_list(["valid", 3])


# Protocols describe behavior without requiring inheritance.
class Reader(Protocol):
    def read(self) -> str:
        ...


class MemoryReader:
    def __init__(self, content: str) -> None:
        self.content = content

    def read(self) -> str:
        return self.content


def read_all(reader: Reader) -> str:
    return reader.read()


assert read_all(MemoryReader("data")) == "data"


# Literal constrains accepted constant values for static tools.
Mode = Literal["read", "write"]


def selected_mode(mode: Mode) -> str:
    return mode


assert selected_mode("read") == "read"


# A cast would not validate or convert this object; narrow instead.
def parse_count(value: object) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdecimal():
        return int(value)
    raise ValueError("count must be a non-negative integer")


assert parse_count("12") == 12
try:
    parse_count("twelve")
except ValueError:
    pass
else:
    raise AssertionError("invalid count must be rejected")


# Any is intentionally confined to a dynamic boundary demonstration.
def dynamic_upper(value: Any) -> str:
    return value.upper()


assert dynamic_upper("dynamic") == "DYNAMIC"
