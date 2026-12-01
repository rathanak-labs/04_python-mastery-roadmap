"""Runnable architecture example: application policy and an injected adapter.

This example uses only the standard library. It demonstrates a vertical slice,
dependency inversion, configuration validation, and idempotent event handling.
"""
from dataclasses import dataclass
from typing import Protocol


class InventoryRepository(Protocol):
    def add(self, sku: str, quantity: int) -> None: ...


class EventPublisher(Protocol):
    def publish(self, event_id: str, event_type: str, payload: dict[str, str | int]) -> None: ...


@dataclass(frozen=True)
class StockReceived:
    event_id: str
    sku: str
    quantity: int


@dataclass(frozen=True)
class Settings:
    request_timeout_seconds: float
    debug: bool = False

    def __post_init__(self) -> None:
        if self.request_timeout_seconds <= 0:
            raise ValueError("request timeout must be positive")


class ReceiveStock:
    def __init__(self, repository: InventoryRepository, publisher: EventPublisher) -> None:
        self._repository = repository
        self._publisher = publisher

    def execute(self, sku: str, quantity: int, event_id: str) -> StockReceived:
        normalized_sku = sku.strip().upper()
        if not normalized_sku:
            raise ValueError("SKU is required")
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if not event_id.strip():
            raise ValueError("event ID is required")

        self._repository.add(normalized_sku, quantity)
        event = StockReceived(event_id, normalized_sku, quantity)
        self._publisher.publish(
            event.event_id,
            "stock.received",
            {"sku": event.sku, "quantity": event.quantity},
        )
        return event


class InMemoryInventory:
    def __init__(self) -> None:
        self.quantities: dict[str, int] = {}

    def add(self, sku: str, quantity: int) -> None:
        self.quantities[sku] = self.quantities.get(sku, 0) + quantity


class InMemoryPublisher:
    def __init__(self) -> None:
        self.events: list[tuple[str, str, dict[str, str | int]]] = []

    def publish(self, event_id: str, event_type: str, payload: dict[str, str | int]) -> None:
        self.events.append((event_id, event_type, payload))


class IdempotentConsumer:
    """Demonstrate deduplication; production storage must be durable/atomic."""

    def __init__(self) -> None:
        self.processed_ids: set[str] = set()
        self.total_received = 0

    def handle(self, event: StockReceived) -> bool:
        if event.event_id in self.processed_ids:
            return False
        self.processed_ids.add(event.event_id)
        self.total_received += event.quantity
        return True


def main() -> None:
    settings = Settings(request_timeout_seconds=2.5)
    assert settings.debug is False

    repository = InMemoryInventory()
    publisher = InMemoryPublisher()

    # Composition root: construct concrete adapters and inject them.
    use_case = ReceiveStock(repository, publisher)
    event = use_case.execute(" sku-42 ", 5, "evt-001")

    assert repository.quantities == {"SKU-42": 5}
    assert len(publisher.events) == 1
    assert event == StockReceived("evt-001", "SKU-42", 5)

    consumer = IdempotentConsumer()
    assert consumer.handle(event) is True
    assert consumer.handle(event) is False
    assert consumer.total_received == 5

    try:
        use_case.execute("SKU-42", 0, "evt-002")
    except ValueError as error:
        assert str(error) == "quantity must be positive"
    else:
        raise AssertionError("invalid quantity should fail")

    assert repository.quantities == {"SKU-42": 5}
    print("architecture vertical slice passed")


if __name__ == "__main__":
    main()
