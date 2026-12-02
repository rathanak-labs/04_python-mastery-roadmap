"""Validated startup configuration for the capstone service."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    database_path: str
    api_token: str
    max_request_bytes: int = 16_384
    log_level: str = "INFO"

    @classmethod
    def from_mapping(cls, values: Mapping[str, str]) -> "Settings":
        database_path = values.get("DATABASE_PATH", "").strip()
        api_token = values.get("API_TOKEN", "")

        if not database_path or database_path == ":memory:":
            raise ValueError("DATABASE_PATH must name a persistent SQLite file")
        if len(api_token) < 24:
            raise ValueError("API_TOKEN must contain at least 24 characters")

        try:
            max_request_bytes = int(values.get("MAX_REQUEST_BYTES", "16384"))
        except ValueError as error:
            raise ValueError("MAX_REQUEST_BYTES must be an integer") from error

        if not 1 <= max_request_bytes <= 1_048_576:
            raise ValueError("MAX_REQUEST_BYTES must be between 1 and 1048576")

        log_level = values.get("LOG_LEVEL", "INFO").upper()
        if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("LOG_LEVEL must be DEBUG, INFO, WARNING, ERROR, or CRITICAL")

        return cls(database_path, api_token, max_request_bytes, log_level)
