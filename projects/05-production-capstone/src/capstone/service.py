"""Application use case and input validation."""

from hashlib import sha256
import re

from capstone.domain import InventoryItem, StockReceipt
from capstone.repository import SQLiteInventoryRepository


_SKU_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")
_KEY_PATTERN = re.compile(r"[A-Za-z0-9._:-]{8,128}\Z")


class ReceiveStock:
    def __init__(self, repository: SQLiteInventoryRepository) -> None:
        self._repository = repository

    def execute(self, sku: object, quantity: object, idempotency_key: object) -> StockReceipt:
        if not isinstance(sku, str) or _SKU_PATTERN.fullmatch(sku.strip()) is None:
            raise ValueError("sku must be 1-64 safe ASCII characters")
        normalized_sku = sku.strip().upper()

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError("quantity must be an integer")
        if not 1 <= quantity <= 1_000_000:
            raise ValueError("quantity must be between 1 and 1000000")

        if (
            not isinstance(idempotency_key, str)
            or _KEY_PATTERN.fullmatch(idempotency_key) is None
        ):
            raise ValueError("Idempotency-Key must be 8-128 safe ASCII characters")

        request_hash = sha256(f"{normalized_sku}\0{quantity}".encode("utf-8")).hexdigest()
        return self._repository.receive_stock(
            idempotency_key=idempotency_key,
            request_hash=request_hash,
            sku=normalized_sku,
            quantity=quantity,
        )

    def get_inventory(self, sku: str) -> InventoryItem | None:
        if _SKU_PATTERN.fullmatch(sku) is None:
            raise ValueError("sku must be 1-64 safe ASCII characters")
        return self._repository.get_inventory(sku.upper())
