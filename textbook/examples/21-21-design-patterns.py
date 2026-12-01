# ruff: noqa: I001
"""Runnable examples for Chapter 21: Pythonic design patterns.

No third-party dependencies or network access are required.
"""
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


FeePolicy = Callable[[float], float]


def checkout(amount: float, fee_policy: FeePolicy) -> float:
    if amount < 0:
        raise ValueError("amount cannot be negative")
    return amount + fee_policy(amount)


def no_fee(amount: float) -> float:
    return 0.0


def percentage_fee(rate: float) -> FeePolicy:
    if rate < 0:
        raise ValueError("rate cannot be negative")
    return lambda amount: amount * rate


class PaymentGateway(Protocol):
    def charge(self, amount_cents: int) -> str:
        """Charge an amount in integer minor units."""


class LegacyGateway:
    def charge_cents(self, cents: int) -> dict[str, str]:
        return {"transaction": f"legacy-{cents}"}


class LegacyGatewayAdapter:
    def __init__(self, gateway: LegacyGateway) -> None:
        self._gateway = gateway

    def charge(self, amount_cents: int) -> str:
        if amount_cents <= 0:
            raise ValueError("amount must be positive")
        response = self._gateway.charge_cents(amount_cents)
        return response["transaction"]


class UserRepository(Protocol):
    def save(self, email: str) -> None:
        """Persist a normalized email address."""


class InMemoryUserRepository:
    def __init__(self) -> None:
        self.saved: list[str] = []

    def save(self, email: str) -> None:
        self.saved.append(email)


class RegisterUser:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def execute(self, email: str) -> None:
        normalized = email.strip().casefold()
        if "@" not in normalized:
            raise ValueError("invalid email")
        self._repository.save(normalized)


@dataclass(frozen=True)
class UserRegistered:
    email: str


class EventBus:
    """Small synchronous observer; deliberately not durable or distributed."""

    def __init__(self) -> None:
        self._subscribers: list[Callable[[UserRegistered], None]] = []

    def subscribe(
        self,
        subscriber: Callable[[UserRegistered], None],
    ) -> Callable[[], None]:
        self._subscribers.append(subscriber)

        def unsubscribe() -> None:
            self._subscribers.remove(subscriber)

        return unsubscribe

    def publish(self, event: UserRegistered) -> None:
        for subscriber in tuple(self._subscribers):
            subscriber(event)


def main() -> None:
    assert checkout(100, no_fee) == 100
    assert checkout(100, percentage_fee(0.03)) == 103

    adapter = LegacyGatewayAdapter(LegacyGateway())
    assert adapter.charge(1_250) == "legacy-1250"

    repository = InMemoryUserRepository()
    service = RegisterUser(repository)
    service.execute("  ADA@EXAMPLE.COM ")
    assert repository.saved == ["ada@example.com"]

    received: list[UserRegistered] = []
    bus = EventBus()
    unsubscribe = bus.subscribe(received.append)
    bus.publish(UserRegistered("ada@example.com"))
    assert received == [UserRegistered("ada@example.com")]

    unsubscribe()
    bus.publish(UserRegistered("grace@example.com"))
    assert received == [UserRegistered("ada@example.com")]

    try:
        service.execute("not-an-email")
    except ValueError:
        pass
    else:
        raise AssertionError("invalid email should be rejected")

    try:
        checkout(-1, no_fee)
    except ValueError:
        pass
    else:
        raise AssertionError("negative checkout amount should be rejected")

    print("design pattern examples passed")


if __name__ == "__main__":
    main()
