def classify_score(score: int) -> str:
    if not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    return "Needs improvement"


scores = [95, 82, 71, 55]
for index, score in enumerate(scores, start=1):
    print(index, classify_score(score))

commands = [("move", 2, 3), ("quit",)]
for command in commands:
    match command:
        case ("move", x, y):
            print(f"Move to {x}, {y}")
        case ("quit",):
            print("Exit")
        case _:
            print("Unknown command")

class Cart:
    def __init__(self, items: list[str]) -> None:
        self.items = items

    def __len__(self) -> int:
        return len(self.items)


empty_cart = Cart([])
cart = Cart(["book"])
assert not empty_cart
assert cart


class Countdown:
    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self):
        current = self.start
        while current > 0:
            yield current
            current -= 1


countdown = Countdown(3)
first = iter(countdown)
second = iter(countdown)
assert next(first) == 3
assert next(first) == 2
assert next(second) == 3
assert list(countdown) == [3, 2, 1]


def handle_message(message: object) -> str:
    match message:
        case {"kind": "greeting", "name": str(name)}:
            return f"Hello, {name}"
        case {"kind": "retry", "attempts": int(attempts)} if attempts < 3:
            return "Retrying"
        case {"kind": "retry", "attempts": int()}:
            return "Retry limit reached"
        case _:
            return "Unsupported message"


assert handle_message({"kind": "greeting", "name": "Ada"}) == "Hello, Ada"
assert handle_message({"kind": "retry", "attempts": 2}) == "Retrying"
assert handle_message({"kind": "retry", "attempts": 3}) == "Retry limit reached"
assert handle_message({"kind": "unknown"}) == "Unsupported message"


values = [1, 2, 3, 4, 5]
odd_values = [value for value in values if value % 2 != 0]
assert odd_values == [1, 3, 5]
