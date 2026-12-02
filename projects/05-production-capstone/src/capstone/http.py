"""Small WSGI adapter: HTTP concerns stay outside the domain and repository."""

import hmac
import json
import logging
import re
import sqlite3
from collections.abc import Callable
from http import HTTPStatus
from io import BytesIO
from typing import Any
from uuid import uuid4

from capstone.config import Settings
from capstone.domain import IdempotencyConflict
from capstone.ports import InventoryRepository
from capstone.repository import SQLiteInventoryRepository
from capstone.service import ReceiveStock

logger = logging.getLogger("capstone.http")
_REQUEST_ID_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,64}\Z")


class RequestTooLarge(Exception):
    """The request body exceeded the configured limit."""


class InventoryApplication:
    def __init__(self, settings: Settings, repository: InventoryRepository) -> None:
        self._settings = settings
        self._repository = repository
        self._receive_stock = ReceiveStock(repository)

    def __call__(
        self,
        environ: dict[str, Any],
        start_response: Callable[[str, list[tuple[str, str]]], object],
    ) -> list[bytes]:
        supplied_request_id = str(environ.get("HTTP_X_REQUEST_ID", ""))
        request_id = (
            supplied_request_id
            if _REQUEST_ID_PATTERN.fullmatch(supplied_request_id)
            else uuid4().hex
        )
        method = str(environ.get("REQUEST_METHOD", "GET")).upper()
        path = str(environ.get("PATH_INFO", "/"))

        try:
            if method == "GET" and path == "/health/live":
                return self._respond(start_response, HTTPStatus.OK, {"status": "live"}, request_id)

            if method == "GET" and path == "/health/ready":
                if self._repository.is_ready():
                    return self._respond(
                        start_response, HTTPStatus.OK, {"status": "ready"}, request_id
                    )
                return self._respond(
                    start_response,
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    {"error": "not_ready"},
                    request_id,
                )

            if method == "GET" and path.startswith("/v1/inventory/"):
                sku = path.removeprefix("/v1/inventory/")
                item = self._receive_stock.get_inventory(sku)
                if item is None:
                    return self._respond(
                        start_response,
                        HTTPStatus.NOT_FOUND,
                        {"error": "inventory_item_not_found"},
                        request_id,
                    )
                return self._respond(
                    start_response,
                    HTTPStatus.OK,
                    {"sku": item.sku, "quantity": item.quantity},
                    request_id,
                )

            if method == "POST" and path == "/v1/stock-receipts":
                if not self._authorized(str(environ.get("HTTP_AUTHORIZATION", ""))):
                    return self._respond(
                        start_response,
                        HTTPStatus.UNAUTHORIZED,
                        {"error": "unauthorized"},
                        request_id,
                        extra_headers=[("WWW-Authenticate", "Bearer")],
                    )
                payload = self._read_json(environ)
                receipt = self._receive_stock.execute(
                    payload.get("sku"),
                    payload.get("quantity"),
                    environ.get("HTTP_IDEMPOTENCY_KEY"),
                )
                return self._respond(
                    start_response,
                    HTTPStatus.OK,
                    {
                        "idempotency_key": receipt.idempotency_key,
                        "sku": receipt.sku,
                        "quantity": receipt.quantity,
                        "quantity_after": receipt.quantity_after,
                        "replayed": receipt.replayed,
                    },
                    request_id,
                )

            return self._respond(
                start_response,
                HTTPStatus.NOT_FOUND,
                {"error": "not_found"},
                request_id,
            )
        except RequestTooLarge:
            return self._respond(
                start_response,
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                {"error": "request_too_large"},
                request_id,
            )
        except IdempotencyConflict:
            return self._respond(
                start_response,
                HTTPStatus.CONFLICT,
                {"error": "idempotency_key_reused"},
                request_id,
            )
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as error:
            return self._respond(
                start_response,
                HTTPStatus.BAD_REQUEST,
                {"error": str(error)},
                request_id,
            )
        except sqlite3.Error:
            logger.exception("database operation failed", extra={"request_id": request_id})
            return self._respond(
                start_response,
                HTTPStatus.SERVICE_UNAVAILABLE,
                {"error": "service_temporarily_unavailable"},
                request_id,
            )

    def _authorized(self, authorization: str) -> bool:
        prefix = "Bearer "
        if not authorization.startswith(prefix):
            return False
        supplied_token = authorization.removeprefix(prefix)
        return hmac.compare_digest(supplied_token, self._settings.api_token)

    def _read_json(self, environ: dict[str, Any]) -> dict[str, Any]:
        content_type = str(environ.get("CONTENT_TYPE", ""))
        if content_type.split(";", maxsplit=1)[0].strip().lower() != "application/json":
            raise ValueError("Content-Type must be application/json")

        raw_length = environ.get("CONTENT_LENGTH", "")
        if not raw_length:
            raise ValueError("Content-Length is required")
        try:
            content_length = int(raw_length)
        except (TypeError, ValueError) as error:
            raise ValueError("Content-Length must be an integer") from error

        if content_length < 0:
            raise ValueError("Content-Length must not be negative")
        if content_length > self._settings.max_request_bytes:
            raise RequestTooLarge

        stream = environ.get("wsgi.input", BytesIO())
        body = stream.read(content_length)
        if len(body) != content_length:
            raise ValueError("request body ended before Content-Length bytes were read")

        payload = json.loads(body.decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object")
        return payload

    @staticmethod
    def _respond(
        start_response: Callable[[str, list[tuple[str, str]]], object],
        status: HTTPStatus,
        payload: dict[str, Any],
        request_id: str,
        extra_headers: list[tuple[str, str]] | None = None,
    ) -> list[bytes]:
        logger.info(
            "http_response",
            extra={"request_id": request_id, "status_code": status.value},
        )
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        headers = [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("X-Request-ID", request_id),
            ("Cache-Control", "no-store"),
        ]
        if extra_headers:
            headers.extend(extra_headers)
        start_response(f"{status.value} {status.phrase}", headers)
        return [body]


def create_app(settings: Settings) -> InventoryApplication:
    repository = SQLiteInventoryRepository(settings.database_path)
    repository.initialize()
    return InventoryApplication(settings, repository)
