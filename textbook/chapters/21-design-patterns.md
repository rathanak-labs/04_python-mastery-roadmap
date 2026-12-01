# Chapter 21 — Design Patterns and SOLID

**Level:** Advanced · **Prerequisites:** Chapters 01–20 · **Python:** 3.11+

## Learning outcomes
Recognize recurring design pressures, apply composition and dependency inversion, implement Strategy/Adapter/Factory/Observer patterns, and avoid overengineering.

## 1. What a design pattern is—and is not
A design pattern is a named, reusable way to organize collaboration between components under a recurring design pressure. It is not a mandatory class diagram. Patterns help teams communicate trade-offs. A simple function is better than a pattern-heavy design when the problem is simple.

The central question is: **what is likely to change, and how can that change be isolated without making the current design harder to understand?**

## 2. SOLID as design heuristics
- **Single Responsibility:** a module/class should have one coherent reason to change.
- **Open/Closed:** make likely variation possible without repeatedly editing stable core logic.
- **Liskov Substitution:** a subtype must preserve the behavioral expectations of its base abstraction.
- **Interface Segregation:** clients should not depend on methods they do not use.
- **Dependency Inversion:** high-level policy should depend on abstractions, not directly on low-level implementation details.

These are heuristics, not mechanical laws. Do not split a tiny class into five abstractions simply to satisfy a slogan.

## 3. Strategy pattern through callables
Strategy allows an algorithm/policy to vary independently from the code that uses it:

~~~python
from collections.abc import Callable

FeePolicy = Callable[[float], float]

def checkout(amount: float, fee_policy: FeePolicy) -> float:
    if amount < 0:
        raise ValueError("amount cannot be negative")
    return amount + fee_policy(amount)

def no_fee(amount: float) -> float:
    return 0.0

def percentage_fee(rate: float) -> FeePolicy:
    return lambda amount: amount * rate

assert checkout(100, no_fee) == 100
assert checkout(100, percentage_fee(0.03)) == 103
~~~

Line-by-line:
1. Callable describes a function accepting a float and returning a float.
2. checkout accepts the policy as an input dependency.
3. The core algorithm validates the amount and delegates fee calculation.
4. no_fee is one strategy.
5. percentage_fee creates a configured strategy using a closure.
6. The caller selects the behavior without checkout knowing the concrete policy.

A class-based strategy is appropriate when the policy has state or multiple operations. A plain callable is often more Pythonic for one operation.

## 4. Adapter pattern
An Adapter translates one interface into another. For example, a legacy payment provider might expose charge_cents while the application expects charge(amount). Write an adapter at the infrastructure boundary rather than scattering provider-specific conditionals through business logic.

## 5. Factory pattern
A factory centralizes object creation when construction is complex or varies by configuration. Do not create a factory that merely returns ClassName() with no added decision or lifecycle value. A simple constructor call is clearer.

## 6. Repository pattern and dependency inversion
A repository abstracts persistence operations behind an interface. The service depends on that interface; an in-memory fake or SQL-backed implementation can be injected:

~~~python
from typing import Protocol

class UserRepository(Protocol):
    def save(self, email: str) -> None:
        ...

class RegisterUser:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def execute(self, email: str) -> None:
        normalized = email.strip().casefold()
        if "@" not in normalized:
            raise ValueError("invalid email")
        self.repository.save(normalized)
~~~

The application service does not depend on SQLite/PostgreSQL details. This improves unit testing and makes infrastructure replacement possible. Do not abstract a database behind a generic repository if the abstraction hides essential query semantics or creates a leaky ORM clone.

## 7. Observer and event-driven design
Observer allows subscribers to react to an event. It can decouple publishers from consumers, but introduces questions about delivery order, duplicate delivery, failure isolation, and lifecycle cleanup. For distributed systems, an in-memory callback is not a durable message queue. Use an outbox/queue pattern when reliable cross-process delivery is required.

## 8. Common mistakes
- Applying patterns before there is a real variation point.
- Using inheritance where composition is simpler.
- Building generic repositories that hide database capabilities.
- Creating interfaces with one implementation and no likely testing/replacement seam.
- Treating SOLID as a checklist.
- Using an in-memory observer when durable delivery is required.

## 9. Best practices and trade-offs
Start with the simplest implementation. Introduce an abstraction when there are multiple implementations, a real boundary, or a testability need. Keep interfaces small and domain-oriented. Prefer dependency injection at composition roots. Document why a pattern exists and what change it isolates.

Every abstraction has costs: more files, indirection, vocabulary, and places to navigate. A good abstraction reduces total change cost; a bad one merely moves complexity around.

## 10. When to use / when not to use
Use Strategy for interchangeable policies, Adapter for incompatible interfaces, Factory for complex creation, and Repository when persistence needs a meaningful boundary. Do not use patterns to decorate simple code with unnecessary layers.

## 11. Language comparison
- **C:** patterns are often expressed through structs/function pointers and explicit ownership conventions.
- **Java:** GoF patterns are historically common due to class/interface-centric design; Python can often use functions/protocols with fewer classes.
- **JavaScript:** closures and object composition support many of the same patterns.
- **PHP:** interfaces, traits, and dependency injection containers support similar structures.

## 12. Practice lab
1. Implement checkout with two fee strategies.
2. Adapt a legacy shipping API to a clean internal interface.
3. Create a factory only if configuration makes construction nontrivial.
4. Inject an in-memory repository into a service test.
5. Document which design principle the abstraction supports and its cost.

**Challenge:** refactor a tightly coupled notification module to support email and SMS providers. Keep domain policy independent of provider SDKs and test each behavior without network access.

## Interview check
- What problem does Strategy solve?
- Explain dependency inversion.
- Why is composition often preferred?
- When is a repository abstraction harmful?
- What does Liskov substitutability mean in behavior, not syntax?

## Further reading
- [PEP 20: The Zen of Python](https://peps.python.org/pep-0020/)
- [PEP 544: Protocols](https://peps.python.org/pep-0544/)
- [Python classes and inheritance](https://docs.python.org/3/tutorial/classes.html)

## 13. Line-by-line worked lab: inject a Strategy

~~~python
from collections.abc import Callable

def checkout(amount: float, fee: Callable[[float], float]) -> float:
    if amount < 0:
        raise ValueError("negative amount")
    return amount + fee(amount)

def percentage(rate: float):
    return lambda amount: amount * rate

total = checkout(100, percentage(0.03))
assert total == 103
~~~

1. Callable describes a function accepting a float and returning a float.
2. checkout receives the policy as an explicit dependency.
3. Validate the input before invoking the policy.
4. Call the injected fee strategy and add its result.
5. percentage captures rate in a closure and returns a callable.
6. The caller chooses the behavior by passing percentage(0.03).
7. The assertion checks the contract.

The policy can be replaced with a no-fee or fixed-fee function without changing checkout. A class is only needed if the strategy has richer state or multiple operations.
## Study checkpoint

**Key takeaways**
- Patterns are named trade-offs, not mandatory templates.
- Composition and dependency inversion isolate change.
- A useful abstraction reduces total change cost rather than merely adding layers.

**Flashcards**
- Q: What is Strategy? A: Injecting interchangeable behavior behind a stable use interface.
- Q: What is Adapter? A: Translating one interface into another.
- Q: What is dependency inversion? A: High-level policy depends on abstractions, not concrete details.

**Mini quiz**
1. When is a plain callable better than a Strategy class?
2. Why can an over-generalized repository be harmful?
3. What does Liskov substitution require behaviorally?

## 14. Production-oriented worked lab: isolate a third-party API with an Adapter

Third-party SDKs change their method names, units, and error types. An adapter keeps those details at the boundary so application code depends on a small stable contract.

~~~python
from typing import Protocol


class PaymentGateway(Protocol):
    def charge(self, amount: float) -> str:
        """Charge an amount expressed in major currency units."""
        ...


class LegacyGateway:
    def charge_cents(self, cents: int) -> dict[str, str]:
        return {"transaction": f"legacy-{cents}"}


class LegacyGatewayAdapter:
    def __init__(self, gateway: LegacyGateway) -> None:
        self._gateway = gateway

    def charge(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")
        cents = round(amount * 100)
        response = self._gateway.charge_cents(cents)
        return response["transaction"]


def record_payment(gateway: PaymentGateway, amount: float) -> str:
    return gateway.charge(amount)


adapter = LegacyGatewayAdapter(LegacyGateway())
assert record_payment(adapter, 12.50) == "legacy-1250"
~~~

Execution walkthrough:
1. PaymentGateway is a Protocol: it describes the behavior the application needs without requiring inheritance.
2. LegacyGateway exposes a different method and accepts integer cents.
3. LegacyGatewayAdapter translates the application contract into the SDK contract and converts the response into a stable string.
4. record_payment depends only on the protocol, not the legacy class.
5. The assertion checks the adapter's observable contract.

In production, use Decimal or integer minor currency units for money rather than binary float; this compact example uses float only to keep the adapter mechanics visible. Also translate provider-specific exceptions into domain-level errors, set timeouts, and make retry behavior depend on idempotency. A fake PaymentGateway can test record_payment without network access.



## 15. Start with change pressure, not a pattern name

A design pattern is a response to a force in the design. Common forces include:
- A policy varies by customer, region, or plan.
- An external API does not match the application's language.
- Construction requires configuration or lifecycle decisions.
- Several consumers need to react to one event.
- Business logic is difficult to test because it creates infrastructure directly.

Use this sequence:

1. Describe the behavior the caller needs.
2. Identify what changes independently.
3. Find the boundary where that variation enters.
4. Choose the smallest interface that expresses the boundary.
5. Keep a direct implementation until a real second implementation or testing need appears.
6. Add the pattern only when it makes the change easier to understand.

The pattern name is a communication tool. The design's value comes from its dependency direction, contracts, and reduced change cost.

## 16. Composition, inheritance, and delegation

Composition means an object holds references to collaborators and delegates work to them. Inheritance means a class reuses or specializes another class's behavior.

```text
Composition:
CheckoutService ---> FeePolicy
        |
        +----------> Inventory
        |
        +----------> PaymentGateway

Inheritance:
SpecialCheckoutService
        |
        +-- is-a CheckoutService
```

Composition is often more flexible because collaborators can be replaced independently. It avoids inheriting methods and state that a subtype may not need. Inheritance is appropriate when the subtype genuinely preserves the behavioral contract of the base type and the shared abstraction is stable.

Do not interpret “prefer composition” as “never inherit.” Use inheritance for true substitutability, framework extension points, and carefully designed template methods. Use composition for assembling capabilities and policies.

Delegation is the mechanism: an object forwards a responsibility to another object. A service that calls `self.payment_gateway.charge(...)` delegates payment execution to its gateway collaborator.

## 17. Protocols and structural subtyping

Python's `typing.Protocol` describes an interface by the operations an object supports. A class does not need to inherit from the Protocol to satisfy it; static type checkers can recognize compatible structure.

```python
from typing import Protocol


class Clock(Protocol):
    def now(self) -> float:
        ...


class SystemClock:
    def now(self) -> float:
        import time
        return time.time()


def elapsed_since(start: float, clock: Clock) -> float:
    return clock.now() - start
```

The caller can pass `SystemClock` or a tiny fake with a deterministic `now` method. This makes time-dependent logic testable without sleeping.

A Protocol is primarily a static typing contract. It does not automatically enforce runtime behavior, validate returned values, or guarantee semantic correctness. Runtime-checkable Protocols offer limited structural checks, not full method-signature or behavioral verification.

Use a small Protocol when it captures a meaningful collaboration boundary. Avoid creating a Protocol for every class when there is no real substitution or testing seam.

## 18. Dependency injection and the composition root

Dependency injection means a component receives the collaborators it needs rather than constructing hidden concrete dependencies internally.

```text
Application startup / composition root
          |
          +--> construct SQL repository
          +--> construct payment adapter
          +--> construct clock
          |
          v
      RegisterOrderService
          |
          +--> OrderRepository protocol
          +--> PaymentGateway protocol
          +--> Clock protocol
```

The composition root is the place where concrete implementations are selected and connected. Domain services remain focused on policy.

Constructor injection is usually the clearest default in Python:

```python
class RegisterOrder:
    def __init__(self, repository, gateway, clock):
        self.repository = repository
        self.gateway = gateway
        self.clock = clock
```

Avoid a global service locator that lets any function fetch arbitrary dependencies. It hides requirements and makes tests order-dependent. Avoid injecting every primitive value when a plain function argument is enough.

## 19. Factory patterns: choose the right level

Factories are useful when creation has a decision, validation, configuration, or lifecycle responsibility:
- Select a provider based on deployment configuration.
- Construct a client with shared timeout, retry, and authentication settings.
- Create a family of related objects consistently.
- Hide a complex construction sequence behind a meaningful name.

A factory can be a function:

```python
def make_payment_gateway(settings, http_session):
    if settings.provider == "legacy":
        return LegacyGatewayAdapter(LegacySdk(http_session))
    if settings.provider == "sandbox":
        return SandboxGateway(http_session)
    raise ValueError("unsupported payment provider")
```

A class-based Factory is useful when the factory itself has state, lifecycle, or several creation methods. A factory that only wraps `return Widget()` adds indirection without hiding meaningful complexity.

Keep configuration validation near application startup so an unsupported provider fails early rather than during a customer request.

## 20. Observer, events, and delivery semantics

An in-process Observer usually maintains subscribers and calls them when an event occurs. This is useful for local UI updates, domain notifications, or decoupled in-process reactions.

But event delivery semantics must be explicit:
- Are subscribers called synchronously?
- Does one subscriber failure prevent later subscribers from running?
- Are duplicate subscriptions allowed?
- Can subscribers unsubscribe?
- Is event order guaranteed?
- Does publication wait for all subscribers?
- Is delivery durable across process restarts?

An in-memory observer is not a message broker. It loses events when the process exits and does not provide cross-process delivery guarantees. For durable business events, use a persisted outbox and a message broker/worker with idempotent consumers. Assume a message may be delivered more than once unless the system proves otherwise.

Prefer explicit event data (often an immutable dataclass) over loosely structured dictionaries when event shape is part of a stable internal contract.

## 21. Functional patterns and Pythonic alternatives

Some patterns are often simpler in Python as functions:
- Strategy can be a callable.
- A small Factory can be a function.
- A Command can be a function or a small object when it needs state.
- Decorators can add cross-cutting behavior around callables.
- Context managers can own resource acquisition and cleanup.

Do not introduce a class solely to name one stateless operation. A class becomes useful when behavior and state belong together, multiple operations form a coherent contract, or object identity/lifecycle matters.

This is not a universal preference for functions. Use classes when invariants and state transitions need an owner.

## 22. Testing patterns and architecture boundaries

Patterns should improve testability without making tests depend on implementation details.

- Use a fake repository to verify domain behavior and persistence calls.
- Use a stub clock to test time-dependent decisions deterministically.
- Use a fake payment gateway to test success, decline, timeout, and retry policies.
- Test an adapter's translation contract at the boundary.
- Test an observer's subscription, ordering, and failure behavior explicitly.
- Keep a smaller number of integration tests for real database/provider wiring.

Mocks are useful for verifying an interaction at a meaningful boundary, but excessive mocking can make tests pass even when the real components cannot work together. A fake with realistic behavior often provides stronger confidence than asserting every internal method call.

## 23. SOLID in practice: a cohesive example

Suppose a notification service sends a message. A tightly coupled implementation might validate a customer, format a message, instantiate an SMTP client, send mail, and write logs in one method. Those concerns change for different reasons.

A better design separates:
- Domain policy: whether a notification should be sent.
- Message formatting: how content is represented.
- Delivery port: the operation the application needs.
- Adapter: how SMTP or an SMS provider implements that port.
- Composition root: which adapter is configured in this deployment.

This supports Single Responsibility and Dependency Inversion. Open/Closed is achieved only if new provider implementations can be added without modifying stable policy. Liskov Substitution requires every provider to preserve the delivery contract, including error and retry semantics. Interface Segregation suggests separating a send-only interface from unrelated administrative operations.

SOLID does not require five classes in every example. A single function plus an injected callable may be the better design for a small policy.

## 24. Complexity and performance

Patterns do not automatically make code faster. Most primarily change coupling, testability, and change isolation.

The runtime overhead of an extra Python method call or delegation is usually small compared with network, database, or file I/O, but it can matter in tight inner loops. Do not remove useful boundaries based on intuition alone; profile representative workloads.

The larger cost is often cognitive:
- Too many abstractions increase navigation and onboarding time.
- A stable seam can reduce changes across many modules.
- An over-generalized interface can constrain useful implementation-specific behavior.
- A global service locator reduces visible dependencies and makes reasoning harder.

Measure design quality by how easily a likely change can be made, reviewed, tested, and safely deployed—not by the number of patterns used.

## 25. Memory and execution trace

Python variables hold references to objects. In dependency injection, a service stores references to its collaborators; it does not necessarily own or create those collaborators.

```text
composition root
   |
   +---- repository object <-----+
   |                             |
   +---- gateway object <----+   |
   |                         |   |
   v                         v   v
RegisterOrderService(repository, gateway)
             |
             v
       execute(order)
             |
             +--> repository.save(...)
             +--> gateway.charge(...)
```

When the service is created, its constructor binds instance attributes to the supplied objects. A method call resolves those attributes and invokes the collaborator. The service's lifetime and collaborator lifetimes should be defined by the application architecture—for example, a request-scoped unit of work versus a process-wide stateless client.

Do not assume dependency injection means every dependency is a singleton. Lifetime must match thread-safety, transaction ownership, request context, and resource cleanup.

## 26. Production checklist and practice progression

Before introducing a pattern, ask:
- What concrete change or risk does it isolate?
- What is the smallest contract the caller needs?
- Who constructs the implementation?
- Who owns its lifetime and cleanup?
- What errors can cross the boundary?
- Can a fake or stub test the policy deterministically?
- Does the abstraction hide useful capabilities?
- Is an integration test needed to verify real wiring?

Practice progression:
1. **Beginner:** inject a callable fee policy.
2. **Easy:** adapt a legacy API with different method names and units.
3. **Intermediate:** define a Protocol and inject a fake repository.
4. **Advanced:** build an observer with unsubscribe and explicit error policy.
5. **Interview:** refactor a service that directly constructs database and HTTP clients.
6. **Real-world project:** implement an order workflow with repository, payment adapter, clock, idempotency, and integration tests.

## 27. Interview prompts, flashcards, mini quiz, and challenge

**Interview prompts**
- Explain the difference between Strategy and State.
- When would you use a Protocol instead of an abstract base class?
- What belongs in a composition root?
- Why is an in-memory Observer not a durable event system?
- How can dependency injection become a service-locator anti-pattern?
- Explain behavioral substitutability with an example of an invalid subtype.
- What evidence would justify introducing a Factory?

**Flashcards**
- Q: What is composition? A: Building behavior by connecting collaborating objects.
- Q: What is delegation? A: Forwarding a responsibility to a collaborator.
- Q: What is structural subtyping? A: Compatibility based on supported operations rather than declared inheritance.
- Q: What is a composition root? A: The application boundary where concrete dependencies are constructed and wired.
- Q: What is the main risk of a global service locator? A: It hides dependencies and makes behavior/testing harder to reason about.

**Mini quiz**
1. Why can a callable be a better Strategy than a class?
2. Does Protocol enforce runtime method behavior automatically?
3. Who should select concrete adapters?
4. What delivery guarantees does an in-memory observer provide?
5. What is the design cost of adding an abstraction with only one trivial implementation?

**Challenge: refactor a notification workflow**

Start with a function that validates a recipient, formats content, constructs an SMTP client, sends a message, and logs the result. Separate the domain policy from the delivery mechanism. Define a narrow delivery Protocol, implement an adapter and a fake, inject a clock if time affects policy, and test success/failure without network access. Explain which SOLID heuristics improved and what extra complexity the abstractions introduced.

## Official documentation

- [Python typing.Protocol](https://docs.python.org/3/library/typing.html#typing.Protocol)
- [PEP 544 — Protocols](https://peps.python.org/pep-0544/)
- [Python abc module](https://docs.python.org/3/library/abc.html)
- [Python dataclasses](https://docs.python.org/3/library/dataclasses.html)
- [Python dependency injection discussion: composition over inheritance (official tutorial on classes)](https://docs.python.org/3/tutorial/classes.html)
- [PEP 20 — The Zen of Python](https://peps.python.org/pep-0020/)
