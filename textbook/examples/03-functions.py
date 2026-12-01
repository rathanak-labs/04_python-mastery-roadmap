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
