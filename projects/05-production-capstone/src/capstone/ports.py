"""Application-facing ports (structural interfaces) for infrastructure adapters."""

from typing import Protocol, runtime_checkable

from capstone.domain import InventoryItem, StockReceipt


@runtime_checkable
class InventoryRepository(Protocol):
    """Operations the stock use cases require from any persistence adapter."""

    def get_inventory(self, sku: str) -> InventoryItem | None: ...

    def receive_stock(
        self,
        *,
        idempotency_key: str,
        request_hash: str,
        sku: str,
        quantity: int,
    ) -> StockReceipt: ...
