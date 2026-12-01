# Chapter 17 — Web Development

**Level:** Intermediate to advanced · **Prerequisites:** Chapters 01–16 · **Python:** 3.11+

## Learning outcomes
Explain the HTTP request lifecycle, design REST endpoints, separate transport and domain logic, validate inputs, distinguish authentication and authorization, manage dependencies, and test web services.

## 1. What a web application does
A web service receives requests and returns responses over HTTP. A request includes a method, path, headers, and sometimes a body. The server routes it to application code. The application validates the input, performs business operations, accesses dependencies, and serializes a response.

A useful separation is:
- **Transport layer:** HTTP routes, request parsing, response status/headers.
- **Application/service layer:** use cases and orchestration.
- **Domain layer:** business rules and invariants.
- **Infrastructure layer:** database, email, external APIs, files.

This separation keeps business rules testable without starting a web server.

## 2. REST resource design
Think in resources and operations:
- GET /products retrieves resources.
- GET /products/{id} retrieves one resource.
- POST /products creates a resource.
- PUT /products/{id} replaces a representation.
- PATCH /products/{id} partially updates.
- DELETE /products/{id} removes a resource.

Use appropriate status codes: 200 for successful responses with content, 201 for creation, 204 for success without a response body, 400 for invalid requests, 401 for missing/invalid authentication, 403 for insufficient permission, 404 for missing resources, 409 for conflicts, and 5xx for server failures. Real APIs should document their exact contract.

## 3. A framework-independent service boundary

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class CreateUser:
    email: str

def register_user(command: CreateUser, repository) -> dict[str, str]:
    email = command.email.strip().casefold()
    if "@" not in email:
        raise ValueError("invalid email")
    repository.save(email)
    return {"email": email, "status": "created"}
~~~

The service normalizes and validates a domain rule, then calls a repository dependency. It does not know about HTTP request objects or status codes. A route handler translates request data into CreateUser and maps expected domain outcomes to HTTP responses.

## 4. FastAPI route example

~~~python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class UserInput(BaseModel):
    email: str

@app.post("/users", status_code=201)
def create_user(payload: UserInput):
    email = payload.email.strip().casefold()
    if "@" not in email:
        raise HTTPException(status_code=422, detail="Invalid email")
    return {"email": email}
~~~

FastAPI uses type declarations and Pydantic models to parse/validate request bodies and generate API schema. This is runtime validation at the boundary, distinct from static type hints. In a real application, move business rules into a service and persist via a repository. Do not treat the simple email check as complete email validation.

## 5. Authentication versus authorization
Authentication asks **who are you?** Authorization asks **what are you allowed to do?** A valid login does not mean the user can access every resource. Enforce authorization on each protected operation and resource, not just in the user interface.

Store passwords with a dedicated password-hashing algorithm and per-password salts; never store plaintext passwords or reversible encryption as a substitute for password hashing. Use established libraries and protocols for sessions, OAuth/OIDC, and token validation. Avoid inventing your own cryptography.

## 6. Dependency injection and request lifetimes
Dependencies include database sessions, authenticated principals, configuration, and service objects. FastAPI's dependency system can provide shared logic and scoped resources. Keep lifetimes explicit: a request-scoped database session should not accidentally be reused across unrelated concurrent requests.

## 7. Middleware and cross-cutting concerns
Middleware wraps request/response processing and is appropriate for concerns such as request IDs, timing, CORS, and some authentication infrastructure. Avoid putting core business rules in middleware because that makes behavior harder to discover and test.

## 8. Security and reliability
- Validate and normalize untrusted inputs.
- Authorize each sensitive resource/action.
- Use parameterized SQL.
- Set request and database timeouts.
- Limit upload size and accepted content types.
- Protect against CSRF where cookie-based browser authentication requires it.
- Configure CORS narrowly; CORS is not authentication.
- Avoid returning stack traces or secrets.
- Rate-limit sensitive endpoints.
- Log request IDs and outcomes without logging credentials or sensitive payloads.

## 9. Testing
Test service logic as unit tests, route contracts as API tests, and critical flows with integration tests. Use dependency overrides or fakes for external services. Test authentication and authorization separately, including the case where an authenticated user attempts to access another user's resource.

## 10. Common mistakes
- Putting all business logic in route functions.
- Treating authentication as authorization.
- Trusting client-provided user IDs or roles.
- Blocking inside async handlers.
- Returning 200 for every outcome.
- Leaking internal exceptions.
- Treating CORS as a security boundary.
- Reusing request-scoped resources across requests.

## 11. Performance and architecture
Measure database queries, response latency, serialization, and external calls. Use pagination and indexes. Cache only when invalidation and consistency are understood. Start with a modular monolith; microservices introduce network, deployment, and data consistency costs and should solve an actual organizational or scaling problem.

Use Flask when you want a small flexible WSGI framework, Django when you need an integrated full-stack framework and ORM/admin ecosystem, and FastAPI when typed APIs and ASGI/async support fit the workload. Choose based on team expertise and project requirements, not popularity alone.

## 12. Language comparison
- **C:** web servers/frameworks are lower-level; Python frameworks provide routing and validation abstractions.
- **Java:** Spring offers dependency injection, filters, and controllers with similar architectural concerns.
- **JavaScript:** Express/Nest/Fastify handle HTTP routing and middleware; async semantics differ.
- **PHP:** Laravel/Symfony provide routing, middleware, ORM, and dependency injection.

## 13. Practice lab
1. Design REST endpoints for products and stock.
2. Implement a service function independent of HTTP.
3. Add request schema validation and clear status mapping.
4. Add authentication and per-resource authorization tests.
5. Add pagination, request IDs, and structured logs.

**Challenge:** build a REST inventory API with create/read/update operations, database migrations, authorization, error mapping, API tests, OpenAPI documentation, and deployment configuration. Include a threat model.

## Interview check
- Explain the request lifecycle.
- Authentication versus authorization?
- What belongs in a route handler versus service?
- What is dependency injection?
- Why is CORS not an authorization mechanism?
- Why choose a modular monolith before microservices?

## Further reading
- [FastAPI tutorial: dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI request body](https://fastapi.tiangolo.com/tutorial/body/)
- [Django security](https://docs.djangoproject.com/en/5.2/topics/security/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)

## 14. Line-by-line worked lab: keep business logic outside HTTP

~~~python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class UserInput(BaseModel):
    email: str

def normalize_email(raw):
    value = raw.strip().casefold()
    if "@" not in value:
        raise ValueError("invalid email")
    return value

@app.post("/users", status_code=201)
def create_user(payload: UserInput):
    try:
        email = normalize_email(payload.email)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"email": email}
~~~

1. Import the framework's application/HTTP exception and Pydantic's model base.
2. Construct the ASGI application object.
3. Declare the request shape; FastAPI uses the model to parse and validate the body.
4. Keep domain normalization in a framework-independent function.
5. strip removes surrounding whitespace; casefold performs Unicode-aware case normalization.
6. Raise a domain validation error for the invalid input.
7. The decorator registers the route and documents the success status.
8. The handler translates the domain error into an HTTP 422 response.
9. Return a serializable response mapping.

This teaching sample omits persistence and authentication. Add both before treating it as a real user-registration endpoint.
## Study checkpoint

**Key takeaways**
- HTTP handlers translate transport concerns; services own application behavior.
- Authentication identifies a principal; authorization checks permission.
- Security must be enforced server-side at each resource/action boundary.

**Flashcards**
- Q: What is dependency injection? A: Supplying a component's dependencies from outside.
- Q: What does 201 mean? A: A resource was created successfully.
- Q: Is CORS authentication? A: No; it is a browser cross-origin policy.

**Mini quiz**
1. Why keep business logic outside route functions?
2. What is the difference between 401 and 403?
3. Why is a modular monolith often a sensible starting point?


## 15. Worked execution trace: test a service without starting HTTP

~~~python
from dataclasses import dataclass


@dataclass(frozen=True)
class CreateUser:
    email: str


class FakeUserRepository:
    def __init__(self):
        self.saved = []

    def save(self, email: str) -> None:
        self.saved.append(email)


def register_user(command: CreateUser, repository: FakeUserRepository):
    email = command.email.strip().casefold()
    if "@" not in email:
        raise ValueError("invalid email")
    repository.save(email)
    return {"email": email, "status": "created"}


def test_register_user_normalizes_and_saves():
    repository = FakeUserRepository()

    result = register_user(CreateUser(" ADA@EXAMPLE.COM "), repository)

    assert result == {
        "email": "ada@example.com",
        "status": "created",
    }
    assert repository.saved == ["ada@example.com"]
~~~

**Why this design is testable:** the service depends on a repository behavior rather than a web framework or a real database. The fake repository records the observable interaction in memory. The test can focus on the business contract without opening a server, making an HTTP request, or creating database state.

**Execution**
1. Construct a fake repository with an empty list.
2. Create an immutable command object containing the raw email.
3. Call the service function.
4. The service trims whitespace and normalizes case.
5. It validates the basic domain rule.
6. It calls `save` on the injected repository.
7. The fake records the normalized address.
8. The test checks both the returned result and the side effect.

**Boundary distinction:** this is a service unit test. A separate API test should verify request parsing, HTTP status mapping, and response serialization. An integration test should verify the real repository and database work together.

**Security reminder:** the simple `"@"` check is only a teaching rule, not complete email validation. Registration also needs duplicate handling, verification policy, abuse controls, and appropriate authorization/business rules.


## 16. HTTP is a protocol contract, not a Python function call

A browser or client and a server communicate through HTTP messages. The framework is an adapter that turns those messages into Python values and turns Python results back into HTTP responses.

```text
Client
  │  DNS lookup, TCP connection, TLS (for HTTPS)
  ▼
Reverse proxy / load balancer
  │  forwards HTTP request
  ▼
WSGI or ASGI server
  │  invokes the Python application
  ▼
Router → middleware → endpoint
  │
  ▼
Service → domain rules → repository
  │
  ▼
Response serialization → server → client
```

An HTTP request has a method, target, headers, and optional body. A response has a status, headers, and optional body. Headers carry metadata; they are not a substitute for validating the body. The server should treat every client-controlled field as untrusted.

### Methods, safety, and idempotency

- **Safe** means the method is intended to be read-only from the client's perspective. GET and HEAD are safe.
- **Idempotent** means repeating the same request has the same intended effect as making it once. GET, PUT, and DELETE are defined as idempotent; POST is not generally idempotent.
- A retry is not automatically safe just because a client timed out. The server may have completed the operation before the connection failed.
- For payment/order creation, use an idempotency key backed by durable storage and a uniqueness constraint. A process-local dictionary is not sufficient across workers or restarts.

PUT normally replaces the target representation; PATCH applies a partial modification. Define PATCH semantics explicitly: omitted fields, explicit nulls, and invalid transitions must not be ambiguous.

### Status codes and error representations

Choose status codes based on the contract, not on which code is easiest to return. A 401 response means valid authentication credentials are absent or unacceptable; a 403 means the server understood the identity but refuses the operation. A 404 can intentionally conceal the existence of a protected resource, but that policy must be consistent.

Return stable machine-readable errors, for example a code, a safe message, and an optional field-error mapping. Do not serialize exception tracebacks, SQL messages, filesystem paths, tokens, or secrets into responses. Keep internal diagnostics in protected logs and correlate them with a request ID.

### Caching and conditional requests

Cache behavior is part of correctness. Cache-Control communicates storage and freshness policy; ETag can identify a representation version; If-None-Match allows a client to revalidate and receive 304 Not Modified. Do not mark personalized or sensitive responses as publicly cacheable. A cache key must include every input that changes the representation, including relevant authorization or locale dimensions.

## 17. WSGI and ASGI: two application interfaces

**WSGI** is the synchronous Python web-server gateway interface. A WSGI server calls an application with an environment mapping and a `start_response` callback; the application returns an iterable of byte strings. Flask is traditionally WSGI-oriented.

**ASGI** is an asynchronous server interface. It supports asynchronous request handling and long-lived connection patterns such as WebSockets. The application is an async callable that receives a scope, receive callable, and send callable. FastAPI and modern Django deployments can use ASGI.

These interfaces describe how the server and application cooperate; they do not dictate the entire internal architecture of a framework.

| Concern | WSGI | ASGI |
|---|---|---|
| Main call shape | Synchronous callable | Asynchronous callable |
| Request body | Environment input stream | Receive events |
| Response | start_response + byte iterable | Send events |
| Long-lived protocols | HTTP-oriented interface | HTTP and WebSocket |
| Concurrency | Server/process/thread model | Event loop plus server/task model |

An `async def` route is not a magic speed switch. It helps when the handler awaits non-blocking I/O. Calling blocking file, network, or database code inside the event loop can stall unrelated requests. CPU-heavy Python work still needs an appropriate process/native-code strategy; async does not itself create CPU parallelism.

## 18. Flask, Django, and FastAPI: choose by system shape

### Flask

Flask is a small WSGI framework. You assemble extensions and application structure as the project grows. Its application factory pattern creates configured application instances; blueprints group routes and related behavior. Request and application contexts make objects such as request and current_app available during a request, but those context-local proxies must not be retained and used after their context ends.

Use Flask when a small, flexible HTTP application is valuable and the team wants to choose its own components. Avoid assuming that a minimal core means there are no architecture or security decisions to make.

### Django

Django is an integrated framework: project settings, apps, URL configuration, views, templates, forms, ORM, migrations, authentication, admin, and security protections work together. Middleware forms an ordered request/response chain. Model managers and querysets construct database queries; querysets are generally lazy until evaluated.

Use Django when the application benefits from a conventional full-stack structure, relational data modeling, admin workflows, forms, and built-in authentication. Avoid bypassing its ORM or security conventions casually; understand the generated SQL and transaction boundaries when performance or correctness matters.

### FastAPI

FastAPI is an ASGI framework centered on typed request/response declarations, dependency injection, and OpenAPI schema generation. Pydantic models validate and serialize data at the boundary. Dependencies can compose authentication, configuration, and resource acquisition. Async endpoints are useful when the awaited libraries are genuinely non-blocking.

Use FastAPI for typed APIs and async-capable services. Avoid assuming annotations validate every value in arbitrary Python code: runtime validation occurs at framework/model boundaries, not for every function call.

### A practical decision rule

Choose based on the application and team:
- Flask: small core, flexible composition, WSGI ecosystem.
- Django: integrated product application with ORM/admin/auth/forms.
- FastAPI: API-first design, validation/schema generation, ASGI and async I/O.

Do not choose a framework solely because it is fashionable. Compare deployment model, ecosystem maturity, team familiarity, async library support, operational requirements, and migration cost.

## 19. Middleware, routing, and dependency lifetimes

A request typically passes through an ordered chain. Middleware can add a request ID, measure duration, enforce a coarse request policy, or attach tracing context. Endpoint code should still perform resource-level authorization. Middleware order matters: an exception handler, CORS layer, authentication layer, and request logger may observe different versions of the request/response depending on their order.

A route should be a thin adapter:
1. Parse transport input.
2. Authenticate the caller.
3. Authorize the requested action and resource.
4. Construct an application command/query.
5. Call a service.
6. Translate expected outcomes into documented HTTP responses.

Dependencies have lifetimes. Configuration is often application-scoped; a database session is commonly request- or unit-of-work-scoped; a transaction should be bounded by a clear operation. Never share a mutable database session or request context across concurrent requests unless the library explicitly documents that it is safe.

## 20. Identity, sessions, tokens, and browser security

Authentication proves a principal's identity. Authorization evaluates whether that principal may perform an action on a resource. Enforce authorization on the server for every protected operation, including object ownership checks. Never trust a user ID, tenant ID, role, or price merely because the client sent it.

A server-side session commonly uses an opaque, unpredictable cookie value that references server-side state. Configure cookies with Secure, HttpOnly, and an appropriate SameSite policy; use HTTPS. Cookie-based authentication introduces CSRF considerations because browsers attach cookies automatically. Use framework CSRF protections for state-changing browser requests.

A signed token is not necessarily encrypted. JWT claims are data that must be validated: signature/algorithm policy, issuer, audience, expiry, not-before, and key rotation are important. Token contents should not contain secrets. OAuth 2.0 is an authorization framework; OpenID Connect adds an identity layer. Use maintained libraries and established flows rather than implementing cryptography or token parsing yourself.

## 21. Web threat model and defensive controls

| Threat | Failure mode | Defensive approach |
|---|---|---|
| SQL injection | Untrusted input changes SQL structure | Parameterized queries; allowlist dynamic identifiers |
| XSS | Untrusted content executes in a browser | Context-aware output escaping; safe templating; CSP as defense in depth |
| CSRF | Browser sends ambient cookies for an unwanted action | CSRF tokens and SameSite policy; verify origin where appropriate |
| Broken object authorization | User changes an ID to access another user's data | Check ownership/permission on every object operation |
| SSRF | Server fetches attacker-selected internal destinations | Egress controls, destination allowlists, DNS/IP validation, redirect limits |
| Credential abuse | Repeated login or reset attempts | Rate limits, monitoring, secure recovery flows |
| Resource exhaustion | Huge bodies, expensive queries, too many requests | Body limits, pagination, timeouts, quotas, bounded concurrency |

CORS controls which browser origins may read certain cross-origin responses. It does not stop curl, a server-side client, or a malicious program from sending requests, and it is not authentication or authorization. Allow only the origins, methods, and headers the application needs; do not combine credentialed requests with a wildcard origin.

Also set upload limits, content-type policy, secure response headers, TLS, secret management, dependency updates, and safe logging. Validate uploaded file content rather than trusting the filename or declared MIME type. Treat redirect targets and outbound URLs as untrusted to reduce SSRF risk.

## 22. Database work, background jobs, and reliability

A request should not hold a database transaction open while waiting for a slow external API. Keep transactions short and define which layer owns commit/rollback. Use connection pools with bounded size and timeouts; account for the total connection budget across all application workers.

Move long-running or retryable work to a background queue when the user does not need the result in the same response. A queue is typically at-least-once delivery: a worker may receive the same job more than once. Make handlers idempotent, record durable job state, use retry limits and backoff, and send permanently failing jobs to a dead-letter workflow. Do not rely on an in-process background task for work that must survive a process crash.

For a workflow that writes to a database and publishes an event, understand the dual-write problem. A transactional outbox records the event in the same database transaction as the domain change; a separate publisher delivers it and marks it sent. Consumers should still deduplicate or be idempotent.

## 23. Testing the web boundary

Test at multiple levels:
- **Unit:** service and domain behavior with fakes; no server or database required.
- **Route/API:** request parsing, validation, status codes, headers, response schema, and dependency overrides using the framework's test client.
- **Integration:** real database behavior, migrations, transaction boundaries, and external adapter contracts.
- **End-to-end:** a small number of critical user journeys against a deployed-like environment.

Test both allowed and denied access. Include cross-user object access, missing/expired credentials, malformed JSON, wrong content type, oversized bodies, duplicate submissions, concurrent updates, timeouts, and safe error responses. A test that only checks a 200 response does not prove the API contract is correct.

Keep test data isolated. Roll back transactions or use disposable databases/schemas where supported. Beware of tests that pass only because they share state or run in a particular order. Contract tests should verify the documented public shape rather than private framework internals.

## 24. Deployment and observability

A typical production path is:

```text
Internet
  │ HTTPS
  ▼
Reverse proxy / load balancer (TLS, limits, routing)
  │
  ▼
WSGI/ASGI server (worker lifecycle, concurrency)
  │
  ▼
Application (configuration, routes, services)
  │
  ├── database / cache
  └── queue / external services
```

Run behind a production-grade server and reverse proxy; do not use a framework's development server as the production deployment plan. Configure trusted proxy headers carefully, otherwise clients may spoof scheme or source-address metadata. Keep secrets outside source control, use least-privilege service credentials, and separate development/staging/production configuration.

Provide liveness and readiness checks with distinct meanings. Liveness asks whether the process should be restarted; readiness asks whether it can safely receive traffic. Graceful shutdown should stop accepting new work, finish or cancel in-flight work within a deadline, and close pools. Observe latency percentiles, error rates, saturation, queue depth, database pool wait, and dependency failures. Use structured logs and traces with correlation IDs, but redact credentials and personal data.

## 25. Performance, complexity, and scaling decisions

For a request that loads a page of (k) records from a properly indexed table of (n) records, index lookup is often approximately (O(\log n + k)), subject to the database engine, index, cache, and query plan. Serializing the response is at least (O(k)) in the output size. A list endpoint that loads related objects one by one can create the N+1 query pattern: one query for the list plus one query per item. Use joins, eager loading, or a carefully designed batch query, then measure.

Concurrency capacity is constrained by more than CPU: worker count, event-loop blocking, database connections, memory per request, upstream quotas, and queue limits all matter. Apply backpressure rather than allowing unbounded work to accumulate. Profile realistic workloads before adding caching, workers, or microservices. A modular monolith is often easier to deploy and reason about until independent scaling or team ownership justifies service boundaries.

## 26. Execution and resource-lifetime trace

For a request-scoped database operation, the conceptual order is:

1. The server accepts the connection and parses HTTP.
2. Middleware establishes request metadata and applies cross-cutting policies.
3. The router selects the endpoint.
4. Authentication establishes the principal; authorization checks the action and resource.
5. Dependency code acquires a database session or service.
6. The endpoint calls the application service.
7. The service performs domain operations and the repository executes parameterized SQL.
8. The unit of work commits on success or rolls back on failure.
9. The framework serializes the response and middleware adds final headers/metrics.
10. Request-scoped resources are released even when an exception occurs.

```text
request begins
   │
   ├── acquire request-scoped resources
   │
   ├── validate → authorize → execute use case
   │                      │
   │                 success / failure
   │                      │
   ├── commit / rollback ─┘
   │
   └── release resources → response
```

This is a conceptual lifecycle; the exact ordering of middleware, dependencies, and exception handlers is framework-specific. Use context managers or framework-supported dependency cleanup so release happens on both success and failure.

## 27. Practice progression

1. **Beginner:** identify request method, path, headers, body, response status, and response body in sample HTTP exchanges.
2. **Easy:** design a resource-oriented CRUD contract and write expected request/response examples.
3. **Intermediate:** implement a service with an injected repository and test validation and conflict behavior.
4. **Advanced:** implement the same small API in one chosen framework; add request-scoped dependencies, structured errors, and authorization.
5. **Interview:** explain WSGI vs ASGI, safe vs idempotent methods, session vs token trade-offs, CSRF vs CORS, and the N+1 query problem.
6. **Real-world project:** build a multi-tenant inventory API with migrations, idempotent order creation, role/object authorization, pagination, rate limits, audit logs, integration tests, health checks, and deployment documentation.

## 28. Flashcards, quiz, and challenge

**Flashcards**
- Q: What does WSGI define? A: A synchronous interface between Python web applications and servers.
- Q: What does ASGI add? A: An async interface suitable for HTTP and long-lived protocols such as WebSockets.
- Q: Is a JWT necessarily encrypted? A: No; signing provides integrity/authenticity, not confidentiality.
- Q: Is CORS an API authorization control? A: No; it is a browser cross-origin policy.
- Q: Why can a timed-out POST be dangerous to retry? A: The server may have completed it even though the client did not receive the response.
- Q: What is an N+1 query? A: One query loads a collection, then one additional query is executed for each item.

**Mini quiz**
1. A client retries a create-order request after a timeout. What durable mechanism can prevent duplicate creation?
2. Why can blocking I/O inside an async endpoint reduce throughput for unrelated requests?
3. What must be checked after authentication before returning a user's invoice?
4. Why does allowing an origin in CORS not prevent direct API calls?
5. Why should a background job be safe to execute more than once?

**Challenge**
Design and implement an inventory API using Flask, Django, or FastAPI. Include a short architecture decision record explaining the framework choice. Define the HTTP contract before coding; isolate domain logic; add authentication and object-level authorization; implement idempotent stock reservation; test success, invalid input, conflicts, duplicate requests, unauthorized access, and database rollback; document migrations, environment variables, deployment, health checks, and operational metrics. Include a threat model and state which guarantees are provided by the framework versus your own code.

## Official documentation

- [Python WSGI reference (PEP 3333)](https://peps.python.org/pep-3333/)
- [ASGI specification](https://asgi.readthedocs.io/en/latest/specs/main.html)
- [Flask application factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/)
- [Flask blueprints](https://flask.palletsprojects.com/en/stable/blueprints/)
- [Django request/response lifecycle](https://docs.djangoproject.com/en/5.2/topics/http/)
- [Django middleware](https://docs.djangoproject.com/en/5.2/topics/http/middleware/)
- [FastAPI async](https://fastapi.tiangolo.com/async/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
