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
