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
