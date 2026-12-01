def calculate_discount(
    price: float,
    rate: float = 0.10,
) -> float:
    if price < 0 or not 0 <= rate <= 1:
        raise ValueError("invalid price or rate")
    return price * (1 - rate)


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


def make_counter():
    count = 0

    def increment():
        nonlocal count
        count += 1
        return count

    return increment


assert calculate_discount(100, rate=0.2) == 80
assert add_tag("python") == ["python"]
assert add_tag("backend") == ["backend"]

counter = make_counter()
assert counter() == 1
assert counter() == 2


# Argument binding and parameter kinds
def describe(name, /, greeting="Hello", *, punctuation="!"):
    return f"{greeting}, {name}{punctuation}"


assert describe("Mina") == "Hello, Mina!"
assert describe("Mina", "Welcome", punctuation=".") == "Welcome, Mina."


# Variadic arguments and unpacking
def audit_event(event_name, *details, actor="system", **metadata):
    return event_name, details, actor, metadata


event = audit_event(
    "file_uploaded",
    "report.pdf",
    2048,
    actor="mira",
    request_id="req-42",
)
assert event == (
    "file_uploaded",
    ("report.pdf", 2048),
    "mira",
    {"request_id": "req-42"},
)


def create_user(username, active=True, *, role="reader"):
    return username, active, role


assert create_user(*("sora", False), **{"role": "editor"}) == (
    "sora",
    False,
    "editor",
)


# Defaults live on the function object.
def make_label(prefix, suffix="!"):
    return f"{prefix}{suffix}"


assert make_label.__defaults__ == ("!",)
assert make_label("Ready") == "Ready!"


# Avoid mutating caller-owned input.
def append_item(item, items=None):
    if items is None:
        items = []
    result = items.copy()
    result.append(item)
    return result


original = ["existing"]
updated = append_item("new", original)
assert original == ["existing"]
assert updated == ["existing", "new"]


# Late binding versus binding a value at function creation.
def late_bound_multipliers():
    return [lambda value: factor * value for factor in range(3)]  # noqa: B023 - intentional late-binding demonstration


def independently_bound_multipliers():
    return [
        lambda value, factor=factor: factor * value
        for factor in range(3)
    ]


assert [fn(10) for fn in late_bound_multipliers()] == [20, 20, 20]
assert [fn(10) for fn in independently_bound_multipliers()] == [0, 10, 20]


# Annotations are metadata, not runtime enforcement.
def repeat_text(text: str, count: int) -> str:
    return text * count


assert repeat_text.__annotations__ == {
    "text": str,
    "count": int,
    "return": str,
}
assert repeat_text("ha", 3) == "hahaha"


# Recursion and its base case.
def factorial(number):
    if number < 0:
        raise ValueError("number must be non-negative")
    if number < 2:
        return 1
    return number * factorial(number - 1)


assert factorial(0) == 1
assert factorial(1) == 1
assert factorial(5) == 120
