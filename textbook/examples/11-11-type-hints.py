from typing import Protocol


class HasPrice(Protocol):
    price: float


def total_price(items: list[HasPrice]) -> float:
    return sum(item.price for item in items)


class Product:
    def __init__(self, price: float) -> None:
        self.price = price


assert total_price([Product(2.5), Product(3.0)]) == 5.5
