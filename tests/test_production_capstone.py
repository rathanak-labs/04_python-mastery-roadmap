"""Integration tests for the production capstone's first vertical slice."""

import json
import logging
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

from capstone.config import Settings
from capstone.http import create_app
from capstone.observability import JsonLogFormatter
from capstone.ports import InventoryRepository
from capstone.repository import SQLiteInventoryRepository

TOKEN = "test-token-that-is-long-enough-123"


def call_wsgi(
    application,
    method: str,
    path: str,
    *,
    payload: object | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], dict[str, object]]:
    body = b"" if payload is None else json.dumps(payload).encode("utf-8")
    environ: dict[str, object] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": "application/json",
        "wsgi.input": BytesIO(body),
    }
    for name, value in (headers or {}).items():
        environ[f"HTTP_{name.upper().replace('-', '_')}"] = value

    captured: dict[str, object] = {}

    def start_response(status: str, response_headers: list[tuple[str, str]]) -> None:
        captured["status"] = int(status.split(maxsplit=1)[0])
        captured["headers"] = dict(response_headers)

    response = b"".join(application(environ, start_response))
    return (
        int(captured["status"]),
        captured["headers"],
        json.loads(response.decode("utf-8")),
    )


class SettingsTests(unittest.TestCase):
    def test_settings_reject_missing_or_short_secrets(self) -> None:
        with self.assertRaises(ValueError):
            Settings.from_mapping({"DATABASE_PATH": "/tmp/capstone.db"})
        with self.assertRaises(ValueError):
            Settings.from_mapping(
                {"DATABASE_PATH": "/tmp/capstone.db", "API_TOKEN": "too-short"}
            )

    def test_settings_validate_log_level(self) -> None:
        with self.assertRaises(ValueError):
            Settings.from_mapping(
                {
                    "DATABASE_PATH": "/tmp/capstone.db",
                    "API_TOKEN": TOKEN,
                    "LOG_LEVEL": "VERBOSE",
                }
            )


class InventoryApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = str(Path(self.temporary_directory.name) / "inventory.db")
        self.settings = Settings(database_path=database_path, api_token=TOKEN)
        self.application = create_app(self.settings)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_health_endpoints_distinguish_liveness_and_readiness(self) -> None:
        live_status, _, live = call_wsgi(self.application, "GET", "/health/live")
        ready_status, _, ready = call_wsgi(self.application, "GET", "/health/ready")
        self.assertEqual(live_status, 200)
        self.assertEqual(live["status"], "live")
        self.assertEqual(ready_status, 200)
        self.assertEqual(ready["status"], "ready")

    def test_legacy_database_is_adopted_without_losing_rows(self) -> None:
        legacy_path = str(Path(self.temporary_directory.name) / "legacy.db")
        with sqlite3.connect(legacy_path) as connection:
            connection.executescript(
                """
                CREATE TABLE inventory (
                    sku TEXT PRIMARY KEY,
                    quantity INTEGER NOT NULL CHECK (quantity >= 0)
                );
                CREATE TABLE stock_receipts (
                    idempotency_key TEXT PRIMARY KEY,
                    request_hash TEXT NOT NULL,
                    sku TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK (quantity > 0),
                    quantity_after INTEGER NOT NULL CHECK (quantity_after >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO inventory (sku, quantity) VALUES ('LEGACY-01', 9);
                """
            )
        repository = SQLiteInventoryRepository(legacy_path)
        repository.initialize()
        self.assertEqual(repository.get_inventory("LEGACY-01").quantity, 9)
        with sqlite3.connect(legacy_path) as connection:
            versions = connection.execute(
                "SELECT version, name, length(checksum) FROM schema_migrations"
            ).fetchall()
        self.assertEqual(versions, [(1, "001_initial_schema.sql", 64)])

    def test_migrations_are_idempotent_and_protocol_is_structural(self) -> None:
        repository = SQLiteInventoryRepository(self.settings.database_path)
        repository.initialize()
        repository.initialize()
        self.assertIsInstance(repository, InventoryRepository)
        with sqlite3.connect(self.settings.database_path) as connection:
            self.assertEqual(
                connection.execute("SELECT count(*) FROM schema_migrations").fetchone()[0],
                1,
            )

    def test_concurrent_receipts_do_not_lose_updates(self) -> None:
        repository = SQLiteInventoryRepository(self.settings.database_path)
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [
                executor.submit(
                    repository.receive_stock,
                    idempotency_key=f"parallel-{index:04d}",
                    request_hash=f"hash-{index}",
                    sku="PARALLEL-01",
                    quantity=1,
                )
                for index in range(24)
            ]
            receipts = [future.result(timeout=10) for future in futures]

        self.assertEqual(len(receipts), 24)
        item = repository.get_inventory("PARALLEL-01")
        self.assertIsNotNone(item)
        self.assertEqual(item.quantity, 24)

    def test_json_log_formatter_emits_safe_structured_fields(self) -> None:
        record = logging.LogRecord(
            "capstone.test", logging.INFO, __file__, 1, "http_response", (), None
        )
        record.request_id = "request-123"
        record.status_code = 200
        payload = json.loads(JsonLogFormatter().format(record))
        self.assertEqual(payload["message"], "http_response")
        self.assertEqual(payload["request_id"], "request-123")
        self.assertEqual(payload["status_code"], 200)
        self.assertTrue(payload["timestamp"].endswith("Z"))
        self.assertNotIn("api_token", payload)

    def test_receipt_updates_inventory_and_returns_correlation_id(self) -> None:
        status, headers, receipt = call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "widget-01", "quantity": 12},
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Idempotency-Key": "receipt-0001",
                "X-Request-ID": "request-0001",
            },
        )
        self.assertEqual(status, 200)
        self.assertEqual(headers["X-Request-ID"], "request-0001")
        self.assertEqual(receipt["sku"], "WIDGET-01")
        self.assertEqual(receipt["quantity_after"], 12)
        self.assertFalse(receipt["replayed"])

        read_status, _, inventory = call_wsgi(
            self.application, "GET", "/v1/inventory/WIDGET-01"
        )
        self.assertEqual(read_status, 200)
        self.assertEqual(inventory["quantity"], 12)

    def test_repeating_same_idempotency_key_does_not_double_stock(self) -> None:
        request = {"sku": "WIDGET-02", "quantity": 7}
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Idempotency-Key": "receipt-0002",
        }
        first_status, _, first = call_wsgi(
            self.application, "POST", "/v1/stock-receipts", payload=request, headers=headers
        )
        replay_status, _, replay = call_wsgi(
            self.application, "POST", "/v1/stock-receipts", payload=request, headers=headers
        )
        self.assertEqual(first_status, 200)
        self.assertEqual(replay_status, 200)
        self.assertEqual(first["quantity_after"], replay["quantity_after"])
        self.assertTrue(replay["replayed"])

        _, _, inventory = call_wsgi(self.application, "GET", "/v1/inventory/WIDGET-02")
        self.assertEqual(inventory["quantity"], 7)

    def test_reusing_idempotency_key_for_different_payload_conflicts(self) -> None:
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Idempotency-Key": "receipt-0003",
        }
        call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "WIDGET-03", "quantity": 2},
            headers=headers,
        )
        status, _, body = call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "WIDGET-03", "quantity": 3},
            headers=headers,
        )
        self.assertEqual(status, 409)
        self.assertEqual(body["error"], "idempotency_key_reused")

    def test_write_requires_bearer_token(self) -> None:
        status, headers, body = call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "WIDGET-04", "quantity": 1},
            headers={"Idempotency-Key": "receipt-0004"},
        )
        self.assertEqual(status, 401)
        self.assertEqual(headers["WWW-Authenticate"], "Bearer")
        self.assertEqual(body["error"], "unauthorized")

    def test_invalid_domain_input_does_not_change_inventory(self) -> None:
        status, _, _ = call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "../etc/passwd", "quantity": 1},
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Idempotency-Key": "receipt-0005",
            },
        )
        self.assertEqual(status, 400)
        read_status, _, _ = call_wsgi(
            self.application, "GET", "/v1/inventory/VALID-01"
        )
        self.assertEqual(read_status, 404)

    def test_database_state_survives_application_recreation(self) -> None:
        call_wsgi(
            self.application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "PERSIST-01", "quantity": 5},
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Idempotency-Key": "receipt-0006",
            },
        )
        restarted_application = create_app(self.settings)
        status, _, inventory = call_wsgi(
            restarted_application, "GET", "/v1/inventory/PERSIST-01"
        )
        self.assertEqual(status, 200)
        self.assertEqual(inventory["quantity"], 5)

    def test_request_body_limit_is_enforced(self) -> None:
        small_settings = Settings(
            database_path=self.settings.database_path,
            api_token=TOKEN,
            max_request_bytes=4,
        )
        limited_application = create_app(small_settings)
        status, _, body = call_wsgi(
            limited_application,
            "POST",
            "/v1/stock-receipts",
            payload={"sku": "LARGE", "quantity": 100},
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Idempotency-Key": "receipt-0007",
            },
        )
        self.assertEqual(status, 413)
        self.assertEqual(body["error"], "request_too_large")


if __name__ == "__main__":
    unittest.main()
