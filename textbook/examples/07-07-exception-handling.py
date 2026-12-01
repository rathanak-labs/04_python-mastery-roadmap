class InvalidAgeError(ValueError):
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
