# Chapter 24 — Software Architecture

**Level:** Advanced · **Prerequisites:** Chapters 01–23 · **Python:** 3.11+

## Learning outcomes
Identify system boundaries, design dependency direction, compare layered and hexagonal architectures, separate domain policy from infrastructure, use architecture decision records, and evolve a modular application without premature distribution.

## 1. What architecture is
Software architecture is the set of important structures and decisions that shape how a system is built and changed. It includes modules, dependencies, runtime components, data ownership, deployment boundaries, and quality attributes such as reliability, security, performance, and maintainability.

Architecture is not a diagram alone. It is a set of decisions with consequences.

## 2. Start with requirements and change pressures
Before selecting a pattern, identify:
- users and important workflows;
- business rules and invariants;
- data ownership and consistency needs;
- expected scale and latency;
- security and privacy constraints;
- operational and deployment constraints;
- likely areas of change.

A system designed for a single team and one database may not need the complexity of microservices. Architecture should follow actual requirements and organizational constraints.

## 3. Layered architecture
A common arrangement is:
- presentation/API layer;
- application/service layer;
- domain layer;
- infrastructure/persistence layer.

The important rule is dependency direction. Domain rules should not need to import a web framework or a database driver. Infrastructure implements interfaces used by higher-level policy.

~~~text
HTTP / CLI
    |
application services
    |
domain rules
    ^
    |
repository / external adapters
~~~

The diagram is conceptual: dependency inversion means implementation details satisfy abstractions required by policy. Keep boundaries explicit and avoid circular dependencies.

## 4. Hexagonal architecture and ports/adapters
Hexagonal architecture describes an application core surrounded by adapters. A **port** is an interface through which the core communicates; an **adapter** implements that interface for a specific technology.

For example, a RegisterUser service can depend on a UserRepository protocol. A SQLite adapter and an in-memory fake implement that protocol. The service is testable without a database. The abstraction is valuable because persistence is a real boundary; it is not automatically valuable for every internal helper.

## 5. Modular monolith versus microservices
A modular monolith is one deployable application with well-defined internal module boundaries. It is often a strong starting point:
- simpler local calls and transactions;
- easier deployment and debugging;
- fewer network failure modes;
- clearer ownership than a tangled monolith.

Microservices introduce independent deployment and scaling but also network latency, partial failure, service discovery, distributed tracing, data ownership, eventual consistency, versioning, and operational overhead. Split services when independent scaling, deployment, ownership, or fault isolation justify those costs.

## 6. Data ownership and consistency
A database schema is an architectural boundary. Decide which component owns each piece of data and which operations must be atomic. Avoid multiple services directly mutating the same tables without clear ownership. Cross-service workflows may require events, sagas, idempotency, and compensating actions rather than one global ACID transaction.

## 7. Architecture Decision Records
An ADR records:
1. context/problem;
2. decision;
3. alternatives considered;
4. consequences and trade-offs;
5. conditions that would trigger reconsideration.

This prevents future developers from having to rediscover why a decision was made. Keep ADRs short and factual.

## 8. Observability and operability are architecture
Logs, metrics, traces, health checks, configuration, and deployment strategy should be considered early. A system that works locally but cannot be diagnosed under failure is not production-ready. Correlation IDs connect events across components; metrics quantify behavior; traces show request paths.

## 9. Common mistakes
- Premature microservices.
- Circular module dependencies.
- Giant service classes that own unrelated workflows.
- Domain logic coupled to framework request objects.
- Abstractions with no meaningful seam.
- Shared database writes across components without ownership.
- Treating diagrams as proof that dependencies are clean.
- Ignoring operability until deployment.

## 10. Best practices and trade-offs
Keep boundaries aligned with cohesive business capabilities. Make dependencies visible. Prefer a modular monolith until independent deployment or scaling has clear value. Keep architecture diagrams small and current. Record important decisions. Review architecture against concrete change requests and failure scenarios.

Do not seek perfect abstraction. A good architecture makes common changes local and rare changes understandable.

## 11. Language comparison
- **C:** modular boundaries are often expressed through headers, compilation units, and explicit interfaces.
- **Java:** packages/modules and dependency-injection frameworks support layered and hexagonal designs.
- **JavaScript:** modules and service boundaries support similar approaches; runtime/deployment choices differ.
- **PHP:** namespaces, service containers, and framework layers support modular application architecture.

## 12. Practice lab
1. Draw the dependency graph of an existing project.
2. Identify domain rules that import infrastructure details.
3. Extract a port/protocol and implement a fake adapter.
4. Write an ADR comparing modular monolith and microservices for a specific workload.
5. Add health checks, request IDs, logs, and a basic operational runbook.

**Challenge:** design the architecture for an inventory platform with API, domain services, repository, background worker, and reporting. Define data ownership, transaction boundaries, failure modes, and deployment topology. Explain why each boundary exists.

## Interview check
- What is a bounded context or module boundary?
- Explain dependency inversion with a concrete example.
- Modular monolith versus microservices?
- Why are distributed transactions difficult?
- What belongs in an ADR?
- How does observability influence architecture?

## Further reading
- [Python packages and modules](https://docs.python.org/3/tutorial/modules.html)
- [PEP 544: structural protocols](https://peps.python.org/pep-0544/)
- [Martin Fowler: Patterns of Enterprise Application Architecture](https://martinfowler.com/eaaCatalog/)
- [Twelve-Factor App](https://12factor.net/)

## 13. Line-by-line worked lab: invert a dependency

~~~python
from typing import Protocol

class UserStore(Protocol):
    def save(self, email: str) -> None:
        ...

class RegisterUser:
    def __init__(self, store: UserStore):
        self.store = store

    def execute(self, email: str) -> None:
        normalized = email.strip().casefold()
        if "@" not in normalized:
            raise ValueError("invalid email")
        self.store.save(normalized)
~~~

1. Protocol defines the behavior the application needs.
2. UserStore requires one save operation.
3. RegisterUser receives the dependency from outside instead of constructing a database adapter itself.
4. The instance stores the supplied object reference.
5. execute normalizes and validates the email.
6. The service calls the abstract operation; it does not know whether storage is SQLite, PostgreSQL, or an in-memory fake.

This makes unit testing easier and keeps the domain/application policy independent of infrastructure. The protocol is a static contract, not a runtime schema validator.
## Study checkpoint

**Key takeaways**
- Architecture is a set of important structures and decisions with consequences.
- Dependency direction and data ownership determine testability and change cost.
- A modular monolith is often a simpler starting point than distributed services.

**Flashcards**
- Q: What is a port? A: An interface through which an application core communicates.
- Q: What is an adapter? A: An implementation that connects an external technology to a port.
- Q: What is an ADR? A: A concise record of context, decision, alternatives, and consequences.

**Mini quiz**
1. Why are microservices more than splitting code into repositories?
2. Why are distributed transactions difficult?
3. What belongs in an architecture decision record?

## 14. Quality attributes and architectural trade-offs

Functional requirements describe what the system does. Quality attributes describe how well it must do it. Common quality attributes include:

| Attribute | Example question | Design consequence |
|---|---|---|
| Reliability | What happens when a dependency is unavailable? | Timeouts, retries, fallback, durable queues |
| Security | Who may perform this operation? | Authentication, authorization, least privilege |
| Performance | What latency and throughput are required? | Indexes, caching, batching, profiling |
| Scalability | Which resource grows with traffic? | Stateless workers, partitioning, queueing |
| Maintainability | How local is a typical change? | Cohesive modules, explicit contracts |
| Operability | Can an incident be diagnosed? | Logs, metrics, traces, runbooks |
| Testability | Can policy be tested without infrastructure? | Dependency inversion, fakes, clear boundaries |

These attributes compete. Strong consistency may increase latency; aggressive caching can reduce latency but complicate invalidation; service isolation can improve fault containment but add network failure modes. Record the requirement and trade-off rather than claiming one architecture is universally best.

## 15. Module boundaries: cohesion before distribution

A good module groups behavior and data that change together. A weak module is merely a folder of unrelated utilities. Start by identifying business capabilities and invariants, then decide which code owns each rule.

Useful boundary questions:
- Which module owns this business rule?
- Which module may change this data?
- What public operations does another module need?
- Can this module be tested without importing a web framework?
- Does a change in one capability force unrelated modules to change?
- Are imports pointing toward stable policy or toward volatile details?

Prefer explicit public interfaces over importing another module's private helpers. Avoid circular imports: they often indicate unclear ownership or dependencies that point in both directions.

## 16. A practical application layout

A small modular application might use:

~~~text
inventory_app/
    pyproject.toml
    src/
        inventory_app/
            __init__.py
            domain/
                __init__.py
                inventory.py
            application/
                __init__.py
                receive_stock.py
            ports/
                __init__.py
                inventory_repository.py
            adapters/
                __init__.py
                memory_inventory_repository.py
            api/
                __init__.py
                routes.py
    tests/
        test_receive_stock.py
~~~

The domain module owns rules such as quantity constraints. The application service coordinates a use case. A port describes the operation needed from persistence. An adapter implements that port. The API translates HTTP input into application calls and maps outcomes into HTTP responses.

This is a conceptual layout, not a mandatory folder template. A small script may be clearer as one module. Add layers when they isolate meaningful change or enable valuable tests.

## 17. Practical lab: build and test a vertical slice

A vertical slice implements one user-visible behavior across the necessary layers. This example receives stock and rejects invalid quantities.

~~~python
from typing import Protocol


class InventoryRepository(Protocol):
    def add(self, sku: str, quantity: int) -> None:
        ...


class ReceiveStock:
    def __init__(self, repository: InventoryRepository) -> None:
        self.repository = repository

    def execute(self, sku: str, quantity: int) -> None:
        normalized_sku = sku.strip().upper()
        if not normalized_sku:
            raise ValueError("SKU is required")
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.repository.add(normalized_sku, quantity)


class MemoryInventory:
    def __init__(self) -> None:
        self.quantities: dict[str, int] = {}

    def add(self, sku: str, quantity: int) -> None:
        self.quantities[sku] = self.quantities.get(sku, 0) + quantity


repository = MemoryInventory()
use_case = ReceiveStock(repository)
use_case.execute(" abc-123 ", 5)
assert repository.quantities == {"ABC-123": 5}
~~~

Execution walkthrough:
1. InventoryRepository describes the persistence capability the use case requires.
2. ReceiveStock receives that dependency; it does not construct a database connection.
3. execute normalizes the identifier and enforces domain/application input rules.
4. Only valid input crosses the repository boundary.
5. MemoryInventory is one adapter implementation, suitable for a focused example or test.
6. The assertion checks the externally visible result of the use case.

A production adapter might persist through SQL, but it should preserve the contract and define transaction behavior. The API layer should handle HTTP-specific concerns; the domain/application layer should not import request or response classes.

A focused test can use the fake adapter:

~~~python
def test_receive_stock_normalizes_sku():
    repository = MemoryInventory()
    use_case = ReceiveStock(repository)

    use_case.execute(" abc-123 ", 5)

    assert repository.quantities["ABC-123"] == 5


def test_receive_stock_rejects_zero_quantity():
    repository = MemoryInventory()
    use_case = ReceiveStock(repository)

    try:
        use_case.execute("ABC-123", 0)
    except ValueError as error:
        assert str(error) == "quantity must be positive"
    else:
        raise AssertionError("expected ValueError")
~~~

In a real test suite, use pytest.raises to express the expected exception. Keep tests near the behavior they protect and test adapters separately against the same contract where practical.

## 18. Transactions, events, and consistency boundaries

Within one relational database, use a database transaction for a set of changes that must succeed or fail together. Do not split one atomic business invariant across several commits.

Across services, there is usually no shared ACID transaction. Common approaches include:
- **Transactional outbox:** write the business change and an event record in the same database transaction; publish the event asynchronously.
- **Idempotent consumer:** record processed event IDs so duplicate delivery does not repeat the business effect.
- **Saga:** coordinate a multi-step workflow with compensating actions when a later step fails.
- **Eventual consistency:** explicitly accept that different views may converge after a delay.

A message broker normally provides delivery semantics that require application-level duplicate handling. Exactly-once claims need careful qualification; idempotency and durable state are practical tools for correctness.

## 19. Architecture Decision Record template

~~~markdown
# ADR-0001: Keep the inventory system as a modular monolith

## Status
Accepted

## Context
One team owns the API, stock rules, and reporting. Current traffic and deployment needs
do not require independent service scaling.

## Decision
Use one deployable application with explicit domain, application, and adapter modules.

## Alternatives considered
- A single unstructured module.
- Multiple independently deployed microservices.

## Consequences
- Local function calls and database transactions remain simple.
- Module boundaries can be tested independently.
- Independent service deployment is not available yet.
- Revisit if team ownership, scaling, or fault-isolation requirements change.
~~~

An ADR should capture why the decision made sense at the time, not pretend that the decision is permanent or universally correct.

## 20. Architecture review checklist

- [ ] Business capabilities and ownership are clear.
- [ ] Dependencies point toward stable policy.
- [ ] Public module interfaces are small and explicit.
- [ ] Domain rules do not depend on transport/framework objects.
- [ ] Data ownership and transaction boundaries are documented.
- [ ] Failure behavior exists for network and database dependencies.
- [ ] Security boundaries and authorization checks are explicit.
- [ ] Logs, metrics, traces, and health checks support operations.
- [ ] Tests cover policy independently from infrastructure.
- [ ] Important trade-offs are recorded in ADRs.

## 21. Additional common mistakes

- Splitting into microservices to hide a poorly modularized codebase.
- Treating a Protocol as proof that two implementations behave identically.
- Creating generic abstractions that erase useful database or framework features.
- Putting all validation in the HTTP controller, allowing other entry points to bypass rules.
- Publishing an event before the database transaction commits.
- Assuming a message is delivered only once.
- Using a distributed architecture without distributed tracing and operational ownership.

## 22. Mastery exercises

**Level 1 — Beginner**
1. Draw a dependency graph for a small application.
2. Identify one business rule and the module that should own it.

**Level 2 — Intermediate**
1. Extract a Protocol for one external dependency.
2. Implement an in-memory adapter and test the use case without a database.
3. Identify a circular import and redesign the boundary.

**Level 3 — Advanced**
1. Write an ADR comparing a modular monolith with microservices for a real workload.
2. Design an outbox flow and explain duplicate event handling.
3. Define data ownership and transaction boundaries for an order workflow.

**Level 4 — Interview**
1. Explain dependency inversion without using the phrase depend on abstractions.
2. Compare layered and hexagonal architecture.
3. Why is a modular monolith often a better starting point?
4. Explain a saga and the role of compensating actions.

**Level 5 — Real-world project**
Design an inventory/order platform with API, domain model, application services, persistence adapters, background worker, and reporting. Provide a module diagram, data ownership map, failure-mode table, one ADR, and tests for a vertical slice. Justify every boundary by a concrete requirement.

## Chapter 24 summary

Architecture is about making important system decisions explicit. Good boundaries keep business policy cohesive, dependencies understandable, data ownership clear, and operations diagnosable. A modular monolith is often the simplest architecture that preserves these qualities. Distributed services should be introduced only when independent ownership, deployment, scaling, or fault isolation justifies their cost.



## 23. Start from a use case and its invariants

Architecture should be driven by important behavior, not by a folder structure chosen in advance. A use case describes an actor's goal and the rules that must remain true while achieving it.

For an inventory system, “receive stock” might have these invariants:
- SKU is normalized before persistence.
- Quantity must be positive.
- A successful receipt changes stock exactly once.
- Failed validation does not change stock.
- The operation can be audited.

The architecture should make these invariants hard to bypass. If both an HTTP endpoint and a scheduled import can receive stock, the business rule belongs in a shared application/domain boundary, not only in the HTTP route.

## 24. Domain model and application service responsibilities

A domain model represents business concepts and invariants. An application service coordinates a use case: loading state, invoking domain behavior, persisting changes, and publishing outcomes at the correct boundary.

Avoid two extremes:
- **Anemic domain model:** all rules live in procedural service code while domain objects are passive data bags.
- **Overbuilt domain model:** every simple record becomes a complex hierarchy with factories, repositories, and abstractions that add no useful protection.

Choose the smallest model that expresses real invariants. Python dataclasses can represent values and entities, but a dataclass does not automatically enforce business validity.

## 25. Dependency direction and the composition root

Dependency inversion is easiest to understand when the application core owns the interface it needs and the outer layer supplies an implementation.

```text
composition root
  | constructs concrete adapter
  | injects adapter
  v
application service ---> repository Protocol
                              ^
                              |
                        SQL adapter
```

The composition root is the place where concrete objects are assembled: CLI startup, web application factory, worker entry point, or dependency container configuration. Keep object construction near the edge. This makes the dependency graph visible and avoids hidden global service locators.

Constructor injection is usually straightforward in Python. Function parameters can also inject dependencies for small use cases. Avoid passing a huge “container” object everywhere; that hides what a component actually needs.

## 26. Configuration and environment boundaries

Configuration belongs at the application boundary. Read environment variables and configuration files once, validate them, and pass typed settings into components. Do not let domain objects read process environment variables directly.

A settings object can make required values explicit:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str
    request_timeout_seconds: float
    debug: bool = False
```

The frozen dataclass prevents attribute reassignment, but it does not validate semantic constraints by itself. Validate that timeouts are positive, secrets are present, and environment-specific values are safe before starting the service. Do not log credentials.

## 27. API contracts and versioning

A module boundary, function interface, HTTP API, and event schema are all contracts. A contract should state:
- accepted input and validation rules;
- successful output;
- errors and retryability;
- idempotency behavior;
- ownership and lifecycle;
- compatibility expectations.

For external APIs, use backward-compatible evolution where practical: add optional fields, avoid silently changing meanings, and version breaking changes. Consumers should ignore unknown optional fields where the format and contract permit. Event schemas need the same discipline because messages can remain in queues or logs long after a producer deploys.

Python type hints improve tooling and communication but do not validate untrusted runtime input. Validate at the boundary before constructing domain values.

## 28. Failure modes are part of the design

For each dependency, ask what happens when it is slow, unavailable, returns malformed data, or succeeds while the caller times out.

| Failure | Possible design response |
|---|---|
| Database unavailable | Fail clearly, bounded retry only where safe, health/readiness status |
| Network timeout | Deadline, idempotent retry policy, useful error classification |
| Duplicate message | Idempotent consumer and durable processed-event record |
| Partial workflow failure | Saga/compensation or explicit pending state |
| Worker crash | Durable queue, visibility timeout, retry/dead-letter policy |
| Invalid user input | Boundary validation and stable error response |

Retries can amplify an outage. Use bounded attempts, exponential backoff with jitter, and an overall deadline. Retry only operations whose semantics make repetition safe. A timeout does not prove the remote operation failed; the server may have completed it while the response was lost.

## 29. Security architecture and trust boundaries

Treat input from users, queues, files, and remote services as untrusted. Define where authentication occurs, where authorization is enforced, and which component owns sensitive data.

- Authenticate the caller at the appropriate edge.
- Authorize each sensitive use case; do not rely only on hidden UI controls.
- Apply least privilege to database and service credentials.
- Keep secrets out of source control, logs, and exception messages.
- Validate file paths, payload sizes, and external URLs.
- Separate public and internal network access.
- Audit sensitive actions without logging unnecessary personal data.

Security is not a middleware-only concern. A domain operation should not be callable through an alternate entry point that bypasses its authorization policy.

## 30. Background work and asynchronous boundaries

Use a background worker when work is long-running, retryable, or should not hold an interactive request open. Define:
- queue durability and delivery semantics;
- message schema and versioning;
- idempotency key;
- retry and dead-letter behavior;
- maximum attempts and processing deadline;
- observability and operator replay procedure.

A queue creates an eventual-consistency boundary. The API may return “accepted” before the work is complete. Make that state visible to clients and document what happens if processing fails. Do not treat an in-process background task as durable work across process restarts.

## 31. Deployment topology follows ownership and failure needs

A modular monolith may deploy as one API process plus separate worker processes using the same codebase and database. This provides operational separation without immediately creating independent network services.

```text
                  +--> API process ------+
client --> load balancer                  |
                  +--> worker process ---+--> database
                         ^                |
                         |                |
                       queue <--- outbox -+
```

The exact topology depends on throughput, isolation, and deployment constraints. Separate processes can scale differently while preserving one application codebase. A separate microservice adds a network and ownership boundary; use it when that boundary has independent value.

## 32. Observability: logs, metrics, and traces

- **Logs** explain discrete events and failures. Use structured fields such as request ID, operation name, and outcome.
- **Metrics** aggregate behavior over time: request count, error rate, queue depth, and latency distributions.
- **Traces** show the path and timing of work across components and dependencies.

Do not use high-cardinality values such as raw user IDs as metric labels. Avoid logging secrets or full sensitive payloads. A correlation/request ID should be propagated across service and worker boundaries where appropriate.

Health checks have different meanings:
- **Liveness:** should this process be restarted?
- **Readiness:** can it safely receive work now?
- **Dependency health:** what is the status of a remote dependency?

A readiness check should not necessarily fail merely because an optional reporting dependency is unavailable. Design health semantics around whether the process can fulfill its primary responsibility.

## 33. Testing architecture through boundaries

Use different test levels for different risks:
- Unit tests for domain rules and application decisions.
- Adapter contract tests to verify implementations satisfy port behavior.
- Integration tests for database transactions, migrations, and external integration semantics.
- API tests for transport contracts, authentication, and error mapping.
- End-to-end tests for a small number of critical workflows.

A fake adapter makes policy tests fast, but it cannot prove SQL transaction behavior. Keep integration tests for the behavior that only the real infrastructure can establish. Avoid mocking every internal method; tests should protect meaningful contracts rather than mirror implementation structure.

## 34. Architecture metrics and warning signs

There is no universal architecture score. Useful signals include:
- number of modules importing private internals from other modules;
- circular dependencies;
- changes that require coordinated edits across unrelated areas;
- frequency of production incidents at a boundary;
- time required to run a focused test suite;
- deployment coupling between independently owned capabilities;
- unclear data ownership and duplicated business rules.

Treat metrics as prompts for investigation, not automatic refactoring triggers. A high number of modules is not inherently good or bad; cohesion and change locality matter more.

## 35. Practice progression, interview prompts, flashcards, and quiz

**Level 1 — Beginner**
1. Describe a user workflow and list its invariants.
2. Draw the API, application service, domain, and repository boundaries.

**Level 2 — Intermediate**
1. Implement a use case with constructor-injected repository Protocol.
2. Add an in-memory fake and an adapter contract test.
3. Move environment/configuration access to the composition root.

**Level 3 — Advanced**
1. Design an outbox and idempotent consumer.
2. Define retry, deadline, and compensation behavior for a multi-step workflow.
3. Create an ADR for a real architecture choice and state its reconsideration trigger.

**Level 4 — Interview**
1. How do you decide whether a module should become a service?
2. What belongs in the domain layer versus application layer?
3. Why does a timeout create an ambiguous outcome?
4. How do you test an adapter without mocking its internals?
5. What is the difference between liveness and readiness?

**Level 5 — Real-world project**
Design and implement a vertical slice for an inventory/order platform. Include API contract, domain invariants, application service, repository port, SQL adapter, transaction boundary, outbox event, idempotent worker, observability, and tests. Write ADRs for at least two important trade-offs.

**Flashcards**
- Q: What is a composition root? A: The boundary where concrete dependencies are constructed and injected.
- Q: Why validate configuration at startup? A: To fail early and keep environment concerns outside core policy.
- Q: Why is retry after timeout ambiguous? A: The remote operation may have succeeded even though its response was lost.
- Q: What is an outbox? A: A durable event record written in the same transaction as the business change.
- Q: What does readiness mean? A: Whether a process can safely receive work now.

**Mini quiz**
1. Why should domain rules not read environment variables?
2. Why is an in-memory fake insufficient to prove SQL isolation behavior?
3. What makes a queue an eventual-consistency boundary?
4. Why can retries worsen an outage?
5. How should a system expose a long-running job's state?

## Chapter 24 summary

Good architecture begins with use cases, invariants, quality attributes, and change pressures. It makes dependency direction, composition, data ownership, contracts, failure handling, security, deployment, and observability explicit. A modular monolith can provide strong internal boundaries without the operational cost of distributed services. Architecture should evolve when evidence and requirements justify the next boundary.

