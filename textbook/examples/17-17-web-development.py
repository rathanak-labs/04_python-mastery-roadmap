# Framework-independent request validation/service boundary example.
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from io import BytesIO
from typing import Any


@dataclass(frozen=True)
class CreateUserRequest:
    email: str


def create_user(request: CreateUserRequest) -> dict[str, str]:
    email = request.email.strip().casefold()
    if "@" not in email:
        raise ValueError("email must contain @")
    return {"email": email, "status": "created"}


assert create_user(CreateUserRequest(" ADA@example.com "))["email"] == "ada@example.com"
# A web framework route should call this service after parsing/authenticating the request.


# A minimal WSGI application using only the Python standard library.
# This demonstrates the server/application boundary, not a production framework.
MAX_BODY_BYTES = 16_384
StartResponse = Callable[[str, list[tuple[str, str]]], None]


def json_response(
    start_response: StartResponse,
    status: str,
    payload: dict[str, str],
) -> Iterable[bytes]:
    body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    start_response(
        status,
        [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
        ],
    )
    return [body]


def wsgi_application(
    environ: dict[str, Any],
    start_response: StartResponse,
) -> Iterable[bytes]:
    """Handle a tiny health endpoint and JSON user-creation endpoint."""
    method = environ.get("REQUEST_METHOD", "GET").upper()
    path = environ.get("PATH_INFO", "/")

    if method == "GET" and path == "/health":
        return json_response(start_response, "200 OK", {"status": "ok"})

    if path != "/users":
        return json_response(start_response, "404 Not Found", {"error": "not_found"})

    if method != "POST":
        start_response(
            "405 Method Not Allowed",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Allow", "POST"),
            ],
        )
        return [b'{"error":"method_not_allowed"}']

    content_type = environ.get("CONTENT_TYPE", "")
    if not content_type.lower().startswith("application/json"):
        return json_response(
            start_response,
            "415 Unsupported Media Type",
            {"error": "expected_application_json"},
        )

    try:
        content_length = int(environ.get("CONTENT_LENGTH") or "0")
    except ValueError:
        return json_response(start_response, "400 Bad Request", {"error": "invalid_length"})

    if content_length <= 0:
        return json_response(start_response, "400 Bad Request", {"error": "empty_body"})
    if content_length > MAX_BODY_BYTES:
        return json_response(
            start_response,
            "413 Content Too Large",
            {"error": "body_too_large"},
        )

    raw_body = environ["wsgi.input"].read(content_length)
    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return json_response(start_response, "400 Bad Request", {"error": "invalid_json"})

    if not isinstance(payload, dict) or not isinstance(payload.get("email"), str):
        return json_response(
            start_response,
            "422 Unprocessable Content",
            {"error": "email_must_be_a_string"},
        )

    try:
        result = create_user(CreateUserRequest(payload["email"]))
    except ValueError:
        return json_response(
            start_response,
            "422 Unprocessable Content",
            {"error": "invalid_email"},
        )

    return json_response(start_response, "201 Created", result)


def call_wsgi(
    method: str,
    path: str,
    body: bytes = b"",
    content_type: str = "application/json",
) -> tuple[str, list[tuple[str, str]], bytes]:
    """Invoke the WSGI callable with a small in-memory server environment."""
    captured: list[tuple[str, list[tuple[str, str]]]] = []

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        captured.append((status, headers))

    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_TYPE": content_type,
        "CONTENT_LENGTH": str(len(body)),
        "wsgi.input": BytesIO(body),
    }
    response_body = b"".join(wsgi_application(environ, start_response))
    status, headers = captured[0]
    return status, headers, response_body


if __name__ == "__main__":
    # Exercise the WSGI boundary without opening a network socket.
    status, headers, body = call_wsgi("GET", "/health")
    assert status == "200 OK"
    assert json.loads(body) == {"status": "ok"}
    assert ("Cache-Control", "no-store") in headers

    status, _, body = call_wsgi(
        "POST",
        "/users",
        b'{"email":" ADA@example.com "}',
    )
    assert status == "201 Created"
    assert json.loads(body) == {
        "email": "ada@example.com",
        "status": "created",
    }

    status, _, body = call_wsgi("GET", "/users")
    assert status == "405 Method Not Allowed"
    assert json.loads(body) == {"error": "method_not_allowed"}

    status, _, body = call_wsgi("POST", "/users", b"{")
    assert status == "400 Bad Request"
    assert json.loads(body) == {"error": "invalid_json"}

    status, _, body = call_wsgi(
        "POST",
        "/users",
        b'{"email":"not-an-address"}',
    )
    assert status == "422 Unprocessable Content"
    assert json.loads(body) == {"error": "invalid_email"}

    status, _, body = call_wsgi(
        "POST",
        "/users",
        b'{"email":"ada@example.com"}',
        content_type="text/plain",
    )
    assert status == "415 Unsupported Media Type"
    assert json.loads(body) == {"error": "expected_application_json"}

    print("web development examples passed")
