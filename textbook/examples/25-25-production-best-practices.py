"""Runnable production-practices example.

Demonstrates deterministic configuration parsing, safe log context, bounded
retry decisions, readiness state, and graceful shutdown intent. It does not
connect to real services or read secrets from the host environment.
"""
import logging
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    environment: str
    request_timeout_seconds: float
    max_attempts: int


def load_settings(values: Mapping[str, str]) -> Settings:
    environment = values.get("APP_ENV", "development").strip().lower()
    if environment not in {"development", "test", "staging", "production"}:
        raise ValueError("unsupported APP_ENV")

    try:
        timeout = float(values.get("REQUEST_TIMEOUT_SECONDS", "3"))
        attempts = int(values.get("MAX_ATTEMPTS", "3"))
    except ValueError as error:
        raise ValueError("timeout and attempts must be numeric") from error

    if not 0 < timeout <= 60:
        raise ValueError("request timeout must be between 0 and 60 seconds")
    if not 1 <= attempts <= 5:
        raise ValueError("max attempts must be between 1 and 5")

    return Settings(environment, timeout, attempts)


class ServiceLifecycle:
    def __init__(self) -> None:
        self._initialized = False
        self._shutting_down = False

    def mark_initialized(self) -> None:
        if self._shutting_down:
            raise RuntimeError("cannot initialize while shutting down")
        self._initialized = True

    def mark_shutting_down(self) -> None:
        self._shutting_down = True

    @property
    def is_ready(self) -> bool:
        return self._initialized and not self._shutting_down


def retry_is_allowed(attempt_number: int, max_attempts: int, idempotent: bool) -> bool:
    """Return whether another attempt is allowed after a transient failure."""
    return idempotent and 1 <= attempt_number < max_attempts


def configure_logger() -> logging.Logger:
    logger = logging.getLogger("production_example")
    logger.setLevel(logging.INFO)
    return logger


def main() -> None:
    settings = load_settings(
        {
            "APP_ENV": "test",
            "REQUEST_TIMEOUT_SECONDS": "2.5",
            "MAX_ATTEMPTS": "3",
        }
    )
    assert settings == Settings("test", 2.5, 3)

    logger = configure_logger()
    logger.info(
        "service configuration validated",
        extra={"environment": settings.environment, "component": "startup"},
    )

    lifecycle = ServiceLifecycle()
    assert lifecycle.is_ready is False
    lifecycle.mark_initialized()
    assert lifecycle.is_ready is True

    assert retry_is_allowed(1, 3, idempotent=True) is True
    assert retry_is_allowed(2, 3, idempotent=False) is False
    assert retry_is_allowed(3, 3, idempotent=True) is False

    lifecycle.mark_shutting_down()
    assert lifecycle.is_ready is False

    try:
        load_settings({"APP_ENV": "production", "REQUEST_TIMEOUT_SECONDS": "0"})
    except ValueError as error:
        assert "between 0 and 60" in str(error)
    else:
        raise AssertionError("invalid timeout should fail")

    print("production practices examples passed")


if __name__ == "__main__":
    main()
