"""Domain values and errors; independent of HTTP and SQLite."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class InventoryItem:
    sku: str
    quantity: int


@dataclass(frozen=True, slots=True)
class StockReceipt:
    idempotency_key: str
    sku: str
    quantity: int
    quantity_after: int
    replayed: bool = False


class IdempotencyConflict(Exception):
    """An idempotency key was reused for a different logical request."""
