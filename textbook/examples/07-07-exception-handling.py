from contextlib import contextmanager\nfrom typing import Iterator\n\n\nclass InvalidAgeError(ValueError):
    """Raised when an age is outside the accepted domain."""


def parse_age(raw: str) -> int:
    try:
        age = int(raw)
    except ValueError as exc:
        raise InvalidAgeError("age must be an integer") from exc
    if age < 0:
        raise InvalidAgeError("age cannot be negative")
    return age


assert parse_age("21") == 21


from contextlib import contextmanager
from typing import Iterator


class InvalidPortError(ValueError):
    """Raised when a configured network port is invalid."""


def parse_port(raw: str) -> int:
    try:
        port = int(raw)
    except ValueError as exc:
        raise InvalidPortError("port must be an integer") from exc
    if not 1 <= port <= 65535:
        raise InvalidPortError("port must be between 1 and 65535")
    return port


assert parse_port("8080") == 8080

try:
    parse_port("not-a-port")
except InvalidPortError as exc:
    assert isinstance(exc.__cause__, ValueError)
else:
    raise AssertionError("invalid port text must raise InvalidPortError")

try:
    parse_port("70000")
except InvalidPortError as exc:
    assert exc.__cause__ is None
else:
    raise AssertionError("out-of-range port must raise InvalidPortError")

# A new exception raised inside an except block receives implicit context.
try:
    try:
        raise OSError("disk unavailable")
    except OSError:
        raise RuntimeError("configuration could not be loaded")
except RuntimeError as exc:
    assert isinstance(exc.__context__, OSError)
    assert exc.__cause__ is None

# Notes add operational context without changing the exception's type.
diagnostic_error = ValueError("invalid setting")
diagnostic_error.add_note("configuration file: app.ini")
assert diagnostic_error.__notes__ == ["configuration file: app.ini"]

# Multiple except* handlers can process different subgroups.
handled_types: list[str] = []
try:
    raise ExceptionGroup(
        "batch validation failed",
        [ValueError("bad value"), TypeError("wrong type")],
    )
except* ValueError as group:
    handled_types.extend(type(error).__name__ for error in group.exceptions)
except* TypeError as group:
    handled_types.extend(type(error).__name__ for error in group.exceptions)
assert sorted(handled_types) == ["TypeError", "ValueError"]


@contextmanager
def tracked_resource(events: list[str]) -> Iterator[None]:
    events.append("acquired")
    try:
        yield
    finally:
        events.append("released")


resource_events: list[str] = []
try:
    with tracked_resource(resource_events):
        raise RuntimeError("operation failed")
except RuntimeError:
    pass
assert resource_events == ["acquired", "released"]

print("exception handling examples passed")
