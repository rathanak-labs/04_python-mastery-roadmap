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


## 14. The layered network model

Networking is easier to reason about when each layer has a narrow responsibility. A useful practical model is the TCP/IP stack:

```text
Application   HTTP, DNS, SMTP, your protocol
      |
Transport     TCP (stream) or UDP (datagrams)
      |
Internet      IP addressing and routing
      |
Link          Ethernet, Wi-Fi, and the local hop
      |
Physical      Signals carried by the medium
```

The familiar seven-layer OSI model is a teaching model; real implementations do not always map one-to-one onto its layers. The key idea is encapsulation: each layer adds metadata needed by its peer. An HTTP message becomes bytes carried by TCP segments, which are carried in IP packets, which are carried by link-layer frames.

A hostname, IP address, port, and URL are not interchangeable:
- A hostname is a human-readable name resolved through DNS or another name service.
- An IP address identifies a network interface/address for routing.
- A port identifies an application endpoint on a host for a transport protocol.
- A URL identifies a resource and includes scheme and authority information.

An endpoint is commonly represented as an address plus a port, with the transport protocol understood from context. TCP port 443 and UDP port 443 are distinct endpoints.

## 15. DNS resolution and address selection

DNS translates names into records such as A (IPv4) and AAAA (IPv6). Resolution may involve caches at the application, operating system, recursive resolver, and authoritative DNS layers. A result can change over time; do not assume a hostname permanently maps to one address.

Python's `socket.getaddrinfo()` is a portable interface for resolving a host/service pair into candidate socket addresses:

```python
import socket

for family, socktype, protocol, canonical_name, sockaddr in socket.getaddrinfo(
    "localhost",
    8080,
    type=socket.SOCK_STREAM,
):
    print(family, socktype, protocol, sockaddr)
```

The returned list can contain IPv4 and IPv6 candidates. Production clients should use APIs that handle address selection and connection fallback appropriately rather than hard-coding an IPv4 address. DNS resolution itself can block; in async programs, use an async-aware networking library or the event loop's resolver facilities.

Security note: resolving a hostname and then connecting to an address creates a time-of-check/time-of-use boundary. For services that fetch user-supplied URLs, validate every resolved address against an explicit policy, account for redirects, and defend against private, loopback, link-local, and metadata-service destinations. A hostname allowlist alone may not be sufficient if DNS can change.

## 16. TCP lifecycle and stream framing

A typical TCP server lifecycle is:

1. Create a socket with the intended address family and stream type.
2. Bind it to a local address and port.
3. Listen for incoming connections.
4. Accept a connection, producing a new connected socket.
5. Exchange bytes using `sendall()` and `recv()`.
6. Close the connected socket and listening socket.

The listening socket accepts connections; the accepted socket carries one connection's bytes. A client normally creates a socket and calls `connect()`.

TCP guarantees an ordered byte stream while a connection remains viable. It does not guarantee that one call to `sendall()` corresponds to one call to `recv()`. The receiver must implement framing. For example, a length-prefixed protocol sends a fixed-width length before the payload:

```text
+----------------------+---------------------------+
| 4-byte unsigned size | exactly size payload bytes|
+----------------------+---------------------------+
```

A robust receiver loops until it has all requested bytes or detects EOF:

```python
def recv_exactly(sock, size):
    chunks = bytearray()
    while len(chunks) < size:
        chunk = sock.recv(size - len(chunks))
        if not chunk:
            raise EOFError("peer closed before the frame was complete")
        chunks.extend(chunk)
    return bytes(chunks)
```

The loop is necessary because `recv(n)` means “return up to n bytes,” not “wait until n bytes arrive.” A zero-length result on a stream socket indicates orderly peer shutdown. Production framing code should also reject unreasonable lengths before allocating or reading the body.

Use `sendall()` when you need the standard library to continue sending until all bytes have been handed to the socket layer or an error occurs. It does not mean the remote application has processed those bytes.

## 17. UDP datagrams and trade-offs

UDP preserves datagram boundaries: one receive operation obtains one datagram (or a truncated datagram if the buffer is too small). It does not establish a connection or provide TCP's built-in reliable ordered delivery. Datagrams can be lost, duplicated, delayed, or reordered.

UDP can be appropriate for real-time media, discovery, telemetry, and protocols that implement their own loss/congestion behavior. It is not automatically faster or better. Applications that need reliability must design sequence numbers, acknowledgements, retransmission policy, congestion control, and duplicate handling carefully. Reimplementing these mechanisms casually can create network congestion and correctness bugs.

## 18. HTTP details that matter in clients

HTTP is an application protocol layered above a transport. Modern HTTP versions differ in transport details (HTTP/1.1 and HTTP/2 commonly use TCP; HTTP/3 uses QUIC over UDP), but application semantics remain defined by HTTP specifications.

For a client, understand:
- **Headers:** metadata such as content type, authorization, caching, and content length.
- **Body framing:** the protocol determines where a message body ends; do not infer it from a single socket read.
- **Connection reuse:** persistent connections avoid repeated TCP/TLS setup costs.
- **Redirects:** a redirect can change the destination and may affect credential forwarding; validate the destination policy after every hop.
- **Content negotiation:** request and response media types should be checked before decoding.
- **Status semantics:** handle the specific API contract, not just “2xx good, everything else bad.”

Use `urllib` for simple standard-library tasks and a maintained HTTP client for application integrations that need pooling, async I/O, robust redirect policy, and ergonomic timeouts. The built-in `http.server` is useful for local learning, not a production internet-facing server.

## 19. Timeouts, deadlines, and cancellation

A timeout is a bound on a particular wait. A multi-stage request may involve DNS, connect, TLS handshake, request write, response headers, and body reads. A connect timeout does not automatically bound all those stages.

A deadline is an absolute end time for the whole operation. Each stage should consume only the remaining budget. This prevents a workflow with many individually “short” waits from taking an unexpectedly long total time.

In asynchronous code, cancellation is cooperative. When a task is cancelled, it should release sockets and other resources in `finally` blocks or async context managers. Do not swallow `asyncio.CancelledError` unless there is a deliberate, well-documented reason. A cancellation request does not prove the remote operation was rolled back.

## 20. Backpressure and resource limits

A network service can receive work faster than it can process it. Without limits, queues, open connections, tasks, and response buffers can grow until memory or file descriptors are exhausted.

Apply limits at several boundaries:
- maximum simultaneous connections or requests;
- bounded queues between reading and processing;
- request and response body size limits;
- header count and header size limits;
- per-client rate limits where appropriate;
- connection and idle timeouts;
- bounded worker pools.

Backpressure means slowing or refusing producers when consumers cannot keep up. It is a correctness and availability feature, not merely a performance optimization.

## 21. Testing network code deterministically

Tests should not depend on a public website, current DNS, or external service availability. Prefer:
- pure unit tests for URL policy, parsing, retry classification, and response validation;
- loopback sockets bound to `127.0.0.1` or `::1`;
- an ephemeral port selected by binding to port `0`;
- a local fake HTTP server;
- injected clocks, sleepers, and transport adapters for retry/deadline tests.

Always close sockets and servers in cleanup paths. Avoid fixed sleeps as synchronization; use events, queues, or protocol handshakes. Test partial frames, early EOF, oversized lengths, slow responses, malformed content, redirects, and cancellation—not only the happy path.

## 22. Operational observability

Useful network-client metrics include request count, success/error count, timeout count, retry count, response-size distribution, and latency percentiles (p50, p95, p99). Include a correlation/request ID where the service contract supports it.

Logs should record enough context to debug a failure—destination service, operation name, status, elapsed time, and a safe error category—without recording authorization headers, cookies, API keys, or sensitive bodies. Distinguish a DNS failure, connection refusal, TLS validation failure, timeout, HTTP error, and invalid response; they point to different failure domains.

## 23. Memory, ownership, and execution trace

A socket is an operating-system resource represented in Python by a socket object. The Python object is not the network connection itself; it owns a handle to a kernel-managed socket endpoint.

```text
Python variable
     |
     v
+-------------------+
| socket.socket obj |
| file descriptor   |-----> OS kernel socket state
+-------------------+              |
                                    v
                              TCP connection
                         local IP:port <-> peer
```

The `with socket.socket(...)` context manager closes the socket on exit, including exceptional exits. Closing the Python wrapper releases its underlying descriptor; TCP shutdown behavior also depends on pending data and the close sequence.

For a length-prefixed receive, the execution flow is:
1. Read the fixed-size header.
2. Decode the declared payload length.
3. Validate the length against the configured maximum.
4. Read exactly that many bytes, looping over partial reads.
5. Decode or parse only after the complete frame has arrived.
6. Handle EOF, timeout, and malformed data as distinct failure cases.

The kernel buffers data independently of Python's local variables. A successful `sendall()` only means the bytes were accepted by the local socket stack; it is not an application-level acknowledgement from the peer.

## 24. Practice progression and interview review

**Level 1 — Beginner**
- Explain the difference between hostname, IP address, port, socket, and URL.
- Write a local TCP echo client and server.

**Level 2 — Easy**
- Add a four-byte length prefix and a maximum frame size.
- Test a peer that closes halfway through a frame.

**Level 3 — Intermediate**
- Build a local HTTP fake server that returns JSON, a 404, a malformed body, and an oversized body.
- Add explicit timeout and response validation behavior.

**Level 4 — Advanced**
- Implement a bounded async client worker queue with cancellation-safe cleanup.
- Add an overall deadline and retry only a simulated idempotent operation.

**Level 5 — Interview**
- Explain why TCP is a stream, what EOF means, and why a timeout is ambiguous.
- Compare TCP and UDP and explain the responsibilities of an application protocol.
- Explain DNS rebinding, SSRF, TLS certificate validation, and retry safety.

**Level 6 — Real-world project**
Build a typed service client for a local fake API. It must have a clear transport boundary, connection/time limits, response-size and content-type validation, safe retries, structured redacted logs, concurrency limits, and deterministic tests.

**Flashcards**
- Q: Does TCP preserve message boundaries? A: No; it provides an ordered byte stream.
- Q: What does `recv(n)` promise? A: Up to n bytes, possibly fewer.
- Q: What is the difference between a socket and a port? A: A socket is an OS-backed communication endpoint; a port is part of transport addressing.
- Q: What does a deadline add beyond a timeout? A: A single end-to-end time budget shared by all stages.
- Q: Why cap frame lengths? A: To prevent untrusted peers from causing excessive memory use or work.

**Mini quiz**
1. Why is `sendall()` not proof that a remote operation completed?
2. Why should a redirect be checked against an SSRF destination policy?
3. What is the difference between TCP EOF and a timeout?
4. Why can an unbounded async queue become a reliability problem?
5. Why should tests use loopback and ephemeral ports instead of a public endpoint?

**Challenge:** extend the runnable example with a bounded length-prefixed protocol, malformed-frame tests, and a deadline-aware client. Explain which guarantees come from Python, which come from TCP, and which are application-level rules.

## 25. Additional official references

- [Socket programming HOWTO](https://docs.python.org/3/howto/sockets.html)
- [socket module](https://docs.python.org/3/library/socket.html)
- [asyncio streams](https://docs.python.org/3/library/asyncio-stream.html)
- [asyncio event loop networking](https://docs.python.org/3/library/asyncio-eventloop.html#asyncio-event-loop)
- [http.server](https://docs.python.org/3/library/http.server.html)
- [HTTP Semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)
- [HTTP/1.1, RFC 9112](https://www.rfc-editor.org/rfc/rfc9112)
- [DNS concepts, RFC 1034](https://www.rfc-editor.org/rfc/rfc1034)
- [TLS 1.3, RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)
