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

