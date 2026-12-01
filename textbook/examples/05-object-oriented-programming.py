from dataclasses import dataclass, field


@dataclass
class Cart:
    items: list[str] = field(default_factory=list)

    def add(self, item: str) -> None:
        if not item:
            raise ValueError("item cannot be empty")
        self.items.append(item)


first = Cart()
second = Cart()

first.add("book")
assert first.items == ["book"]
assert second.items == []
print(first, second)
