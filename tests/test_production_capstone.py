"""Integration tests for the production capstone's first vertical slice."""

import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from capstone.config import Settings
from capstone.http import create_app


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
