# Chapter 15 — Networking

**Level:** Advanced · **Prerequisites:** Chapters 01–14 · **Python:** 3.11+

## Learning outcomes
Explain the client/server model, distinguish TCP and UDP, understand DNS/HTTP/TLS at an application level, use timeouts and bounded reads, design safe retries, and validate remote data.

## 1. Why networking is different
A local function call usually returns quickly or raises an exception in the same process. A network request crosses machines and infrastructure you do not control. It can be delayed, dropped, duplicated at the application level, rejected, or interrupted after the remote side has already performed an action.

Network code must assume failure and partial knowledge. A timeout does not prove the server did not process the request; it only means the client did not receive a timely response.

## 2. Client/server and transport basics
A client initiates communication; a server listens for connections or datagrams. DNS resolves a hostname to network addresses. TCP provides a reliable ordered byte stream; it does not preserve application message boundaries. UDP sends datagrams without TCP's delivery/order guarantees.

TLS protects communication confidentiality and integrity and authenticates the server when certificate validation is performed correctly. HTTPS is HTTP over TLS. Do not disable certificate verification to “fix” a connection problem.

## 3. HTTP request/response model
An HTTP request has a method, target, headers, and optional body. A response has a status code, headers, and optional body. Methods communicate intent:
- GET retrieves a representation and should be safe/idempotent.
- POST commonly creates or triggers processing and is not automatically idempotent.
- PUT generally replaces a target representation and is defined as idempotent.
- DELETE is defined as idempotent in its intended effect, though responses can differ.

Status codes are meaningful contracts: 2xx indicates success, 3xx redirection, 4xx client-side issues, and 5xx server-side errors. Read the API's specific semantics rather than treating every non-200 response as identical.

## 4. A bounded HTTP request using the standard library

~~~python
from urllib.error import HTTPError
from urllib.request import Request, urlopen

def fetch_text(url: str, timeout: float = 5.0) -> str:
    request = Request(
        url,
        headers={"User-Agent": "python-learning-example/1.0"},
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            if response.status != 200:
                raise RuntimeError(f"unexpected status: {response.status}")
            payload = response.read(100_000)
    except HTTPError as exc:
        raise RuntimeError(f"HTTP request failed: {exc.code}") from exc
    return payload.decode("utf-8")
~~~

Line-by-line:
1. Request builds a request with an explicit user-agent.
2. urlopen performs the blocking request.
3. timeout limits the time allowed for relevant blocking operations; it is not a complete end-to-end deadline across every stage of a complex workflow.
4. with ensures the response resource is closed.
5. status is checked before interpreting the body.
6. read(100_000) limits bytes read in this example; production code should also enforce response-size and content-type policy.
7. decode converts bytes to text using the expected encoding. Invalid UTF-8 raises UnicodeDecodeError.

urllib.request.urlopen normally raises HTTPError for HTTP error responses such as 404 or 500, before a response object reaches the status check. The example translates that exception while preserving its cause. The explicit status check still rejects non-200 responses that are returned normally, such as 204.

This example is synchronous. In async applications use an async HTTP client instead of calling blocking urlopen directly inside the event loop.

## 5. Socket model and message framing
TCP is a stream. One recv call may return fewer bytes than the sender wrote. Applications need a framing rule: fixed-size messages, a length prefix, a delimiter with escaping, or a higher-level protocol such as HTTP.

A socket can be blocking, non-blocking, or configured with a timeout. Set timeouts deliberately. Use maintained protocol libraries for HTTP rather than hand-implementing parsing, redirects, TLS, cookies, and connection pooling.

## 6. Retry design and idempotency
Retries are useful for transient failures, but dangerous if the operation may have succeeded remotely. If a client times out after sending a payment request, retrying blindly could charge twice.

Good retry policy:
- retry only classified transient failures;
- retry safe or idempotent operations, or use an idempotency key;
- use bounded attempts and exponential backoff with jitter;
- set an overall deadline;
- respect server-provided retry guidance;
- avoid retry storms during outages.

A retry loop without a limit can amplify an incident.

## 7. Security at the network boundary
- Use HTTPS and validate certificates.
- Never put secrets in URLs or logs.
- Validate remote JSON against an expected schema.
- Limit response sizes and decompression ratios.
- Treat redirects and user-supplied URLs carefully to avoid SSRF.
- Apply authentication and authorization separately.
- Avoid leaking internal exception details to remote clients.
- Keep dependencies patched.

## 8. Common mistakes
- No timeout.
- Assuming one read returns a complete message.
- Retrying non-idempotent operations blindly.
- Trusting remote response content.
- Disabling TLS certificate verification.
- Logging access tokens or personal data.
- Using blocking clients in async request handlers.
- Allowing arbitrary user-controlled URLs in server-side fetch features.

## 9. Performance and complexity
Network latency usually dominates the CPU cost of small request/response operations. Connection pooling reduces repeated handshake overhead. Concurrency improves throughput only when the downstream service can handle it. Bound concurrency and response sizes; measure p50/p95/p99 latency and failure rates rather than only average duration.

Use a high-level HTTP client for application APIs. Use raw sockets when learning transport behavior or implementing a specialized protocol. Do not hand-roll TLS or HTTP parsing in production.

## 10. Language comparison
- **C:** sockets expose low-level OS networking; Python wraps sockets and offers higher-level clients.
- **Java:** sockets and HTTP clients provide similar primitives, with different async/concurrency APIs.
- **JavaScript:** fetch and Node networking APIs abstract HTTP; browser security adds CORS behavior.
- **PHP:** streams and cURL are common HTTP options; Python's urllib/socket APIs serve analogous roles.

## 11. Practice lab
1. Build a local TCP echo server and client; implement framing.
2. Make an HTTP request with a timeout and bounded response read.
3. Validate a JSON response and handle malformed data.
4. Implement bounded exponential backoff for a simulated transient operation.
5. Add an idempotency key to a mock create-payment endpoint.

**Challenge:** build a service integration client with connection reuse, timeouts, typed response parsing, safe retry rules, structured logs with secrets redacted, and tests using a local fake server.

## Interview check
- TCP versus UDP?
- Why can a TCP recv return fewer bytes than expected?
- What does timeout mean and not mean?
- What is idempotency and why does it matter for retries?
- Why must TLS verification remain enabled?

## Further reading
- [socket](https://docs.python.org/3/library/socket.html)
- [urllib.request](https://docs.python.org/3/library/urllib.request.html)
- [http.client](https://docs.python.org/3/library/http.client.html)
- [HTTP Semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
- [TLS 1.3, RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)

## 12. Line-by-line worked lab: bounded HTTP read

~~~python
from urllib.request import Request, urlopen

def fetch_status(url):
    request = Request(url, headers={"User-Agent": "learning-client/1.0"})
    with urlopen(request, timeout=3.0) as response:
        body = response.read(4096)
        return response.status, body
~~~

1. Request constructs an HTTP request with an explicit user-agent.
2. urlopen performs blocking network I/O.
3. timeout bounds relevant blocking operations such as connection/read waits; it is not a complete workflow deadline.
4. with closes the response resource on normal and exceptional exits.
5. read(4096) limits this read to at most 4096 bytes.
6. The function returns a status code and raw bytes; decoding and schema validation belong to the caller.

A production client also needs an overall deadline, content-type checks, redirect/SSRF policy, response-size limits, retry classification, and safe logging.
## Study checkpoint

**Key takeaways**
- Network boundaries are failure-prone and only partially observable.
- Timeouts, response limits, TLS validation, and schema validation are baseline requirements.
- Retries must be bounded and safe for the operation's idempotency semantics.

**Flashcards**
- Q: Does a timeout prove the server did nothing? A: No; the request may have completed remotely.
- Q: What is TCP? A: A reliable ordered byte stream, not a message-framed protocol.
- Q: What makes a retry safe? A: Idempotent semantics or a correctly enforced idempotency key, plus bounded policy.

**Mini quiz**
1. Why can recv return fewer bytes than requested?
2. Why is disabling TLS verification unsafe?
3. What is SSRF and why does user-controlled URL fetching need controls?


## 13. Worked execution trace: bounded retry with backoff

~~~python
import random
import time


class TemporaryFailure(Exception):
    pass


def retry_idempotent(operation, attempts=4, base_delay=0.1, max_delay=2.0):
    for attempt in range(attempts):
        try:
            return operation()
        except TemporaryFailure:
            if attempt == attempts - 1:
                raise

            ceiling = min(max_delay, base_delay * (2 ** attempt))
            time.sleep(random.uniform(0, ceiling))


attempts_seen = 0


def sometimes_unavailable():
    global attempts_seen
    attempts_seen += 1
    if attempts_seen < 3:
        raise TemporaryFailure("try again")
    return "ok"


assert retry_idempotent(sometimes_unavailable) == "ok"
~~~

**Why this works:** transient failures may disappear, but immediate synchronized retries can overload an unhealthy service. Exponential backoff increases the wait window after each failure; jitter randomizes the actual delay so many clients are less likely to retry at the same instant.

**Execution trace**
- Attempt 1 fails; delay is randomly chosen from 0 to 0.1 seconds.
- Attempt 2 fails; delay is randomly chosen from 0 to 0.2 seconds.
- Attempt 3 succeeds; the result is returned immediately.
- If the final attempt fails, the exception is re-raised rather than hidden.

**Safety contract:** this helper is appropriate only when retrying the operation is safe—typically an idempotent operation or one protected by a server-enforced idempotency key. Do not wrap arbitrary payment/order creation calls in this helper without such a contract.

**Production gaps to address:** classify more than one transient exception when appropriate, respect Retry-After, add an overall deadline, make the clock/sleeper injectable for deterministic tests, and emit structured attempt metrics without logging secrets. This example intentionally retries only the custom exception.

**Complexity:** with A attempts, the operation can execute at most A times. The waiting time is bounded by the configured delay cap per retry, but the operation's own duration must also be constrained by timeouts/deadlines.
