# Chapter 05 — Object-Oriented Programming

**Level:** Beginner to intermediate · **Prerequisites:** Chapters 01–04 · **Python:** 3.11+

## Learning outcomes
Model state and behavior with classes, distinguish instance/class attributes and method binding, use composition and inheritance intentionally, understand properties/dataclasses, and inspect method resolution order.

## 1. Why object-oriented programming exists
Many systems contain entities with state and behavior: an order has line items and can calculate a total; a bank account has a balance and accepts deposits. OOP groups related state and operations behind an interface.

A class is not automatically the best design. Use a function or data structure when simpler. The goal is to model a meaningful concept and protect its invariants, not to turn every noun into a class.

## 2. Class and instance: a worked example

~~~python
class BankAccount:
    def __init__(self, owner: str, opening_balance: int = 0) -> None:
        if opening_balance < 0:
            raise ValueError("opening balance cannot be negative")
        self.owner = owner
        self._balance = opening_balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount

    @property
    def balance(self) -> int:
        return self._balance


account = BankAccount("Ada", 100)
account.deposit(50)
assert account.balance == 150
~~~

Line-by-line:
- class executes a class body and creates a class object.
- __init__ initializes an instance; it is not technically the allocator.
- self receives the instance as the first argument of a bound instance method.
- self.owner and self._balance create instance attributes.
- A leading underscore signals internal use by convention; it is not enforced privacy.
- deposit changes state only after validating the amount.
- property exposes a method through attribute access, giving callers a read-only interface.
- account.deposit(50) supplies account as self through method binding.

## 3. Instance attributes and class attributes
Instance attributes belong to one instance. Class attributes are shared through the class unless shadowed:

~~~python
class Employee:
    company = "Acme"  # shared class attribute

    def __init__(self, name):
        self.name = name  # per-instance attribute
~~~

Do not store per-instance mutable state in a class-level list/dict unless sharing is intentional. Otherwise one instance's mutation appears in other instances.

## 4. Dataclasses for data-centric objects

~~~python
from dataclasses import dataclass, field

@dataclass
class ShoppingCart:
    items: list[str] = field(default_factory=list)

    def add(self, item: str) -> None:
        self.items.append(item)

first = ShoppingCart()
second = ShoppingCart()
first.add("book")
assert second.items == []
~~~

@dataclass generates common methods such as initialization and representation from annotated fields. default_factory=list creates a separate list for each instance. Dataclasses do not automatically validate runtime values. frozen=True prevents ordinary field reassignment but does not deeply freeze mutable objects held in fields.

## 5. Composition versus inheritance
Composition means an object collaborates with another object. Inheritance models an is-a relationship and reuses behavior through a hierarchy.

~~~python
class EmailSender:
    def send(self, message: str) -> str:
        return f"email: {message}"

class NotificationService:
    def __init__(self, sender):
        self.sender = sender

    def notify(self, message: str) -> str:
        return self.sender.send(message)

service = NotificationService(EmailSender())
assert service.notify("Hello") == "email: Hello"
~~~

The service depends on sender behavior rather than inheriting its implementation. This makes replacement and testing easier. Use inheritance when a subtype genuinely satisfies the base type's behavioral contract. A subtype that violates that contract breaks substitutability.

## 6. Descriptors, methods, and MRO
Functions defined in a class are descriptors. Accessing one through an instance produces a bound method that remembers the instance. Attribute lookup can involve data descriptors, instance attributes, non-data descriptors, and inherited attributes according to the method resolution order. Properties are descriptors; this mechanism powers many Python features.

Python uses C3 linearization to determine method lookup order. Inspect it with ClassName.mro(). In cooperative multiple inheritance, use super() consistently and keep method signatures compatible. Do not use multiple inheritance just to reuse a few lines; composition is often easier to reason about.

## 7. Memory picture

~~~text
BankAccount class object
  |-- __init__
  |-- deposit
  |-- balance property

account ------> instance
                  |-- owner = "Ada"
                  |-- _balance = 150
~~~

The class stores behavior; the instance stores its own state. Attribute lookup may find a value on the class when it is not in the instance namespace.

## 8. Common mistakes
- Forgetting self in an instance method.
- Confusing __init__ with allocation (__new__).
- Using mutable class attributes for per-instance state.
- Exposing state that allows invalid transitions.
- Inheriting for code reuse without a real subtype relationship.
- Making properties perform expensive or surprising side effects.
- Assuming dataclass annotations enforce types at runtime.

## 9. Best practices and trade-offs
Keep classes cohesive and small. Make invalid states difficult to represent. Prefer composition and dependency injection. Use dataclasses for transparent records, not as a substitute for domain behavior. Test public behavior. Apply SOLID pragmatically rather than mechanically.

Object indirection can improve maintainability but adds lookup and cognitive overhead. Complexity is determined by the methods and data structures used; object-oriented syntax does not make an algorithm faster.

Use a class when state and related behavior have a meaningful lifecycle or invariant. Use a dataclass for mostly-data records and functions for stateless transformations. Do not create a class solely to wrap one function.

## 10. Language comparison
- **C:** structs group data while functions are separate by convention; Python classes combine data and methods.
- **Java:** both use classes/inheritance; Python emphasizes duck typing, descriptors, and dynamic lookup.
- **JavaScript:** prototypes/classes support inheritance, but property lookup and binding differ.
- **PHP:** classes/traits support reuse; Python has its own MRO and descriptor model.

## 11. Practice lab
1. Implement a Product dataclass with validated price behavior.
2. Implement a Cart that composes products and calculates a total.
3. Create two instances and prove their mutable state is independent.
4. Inject a fake sender/repository and test a service without external I/O.
5. Inspect __dict__, type(obj), and Class.mro().

**Challenge:** build an inventory domain model with Product, StockItem, and InventoryService. Define invariants, avoid shared mutable defaults, test failure cases, and justify composition/inheritance choices.

## Interview check
- Class versus instance?
- Why is self explicit?
- What is the descriptor protocol?
- When prefer composition to inheritance?
- What does MRO determine?
- What does dataclass generate and not guarantee?

## Further reading
- [Python tutorial: classes](https://docs.python.org/3/tutorial/classes.html)
- [Data model: special method names](https://docs.python.org/3/reference/datamodel.html#special-method-names)
- [Descriptor HOWTO](https://docs.python.org/3/howto/descriptor.html)
- [dataclasses](https://docs.python.org/3/library/dataclasses.html)

## Study checkpoint

**Key takeaways**
- Classes model state and behavior; instances hold per-object state.
- Composition is often easier to evolve than inheritance.
- Descriptors explain method binding and properties.

**Flashcards**
- Q: What does self refer to? A: The instance supplied to a bound instance method.
- Q: What does default_factory do in a dataclass? A: Creates a fresh default value for each instance.
- Q: What does MRO determine? A: The order used for attribute/method lookup.

**Mini quiz**
1. Why is a mutable class attribute dangerous for per-instance state?
2. What is the difference between __new__ and __init__?
3. When should you prefer a function over a class?


## 12. Worked execution trace: attribute lookup and method binding

~~~python
class Greeter:
    greeting = "Hello"

    def greet(self, name: str) -> str:
        return f"{self.greeting}, {name}"


person = Greeter()
print(person.greet("Ada"))
~~~ 

**Why this works:** the class object stores the function descriptor for `greet`. Looking up that function through an instance invokes the descriptor protocol and produces a bound method. The bound method carries the instance, so the call supplies `person` as `self` automatically.

**Execution**
1. Python executes the class body and creates the class object `Greeter`.
2. The class namespace contains `greeting` and the function object `greet`.
3. `Greeter()` creates an instance; `__init__` is not required for an instance with no custom initialization.
4. `person.greet` first performs attribute lookup. The function found on the class implements descriptor behavior.
5. Descriptor access through the instance creates a bound method whose function is `Greeter.greet` and whose instance is `person`.
6. Calling it with `"Ada"` supplies that instance as the first argument.
7. Inside the function, `self.greeting` finds no instance attribute named `greeting`, then finds the class attribute.
8. The f-string creates the result `"Hello, Ada"`.

**Memory picture**

~~~text
Greeter class object
  |-- greeting ──► "Hello"
  |-- greet ─────► function descriptor

person ──────────► Greeter instance
                       |
                       +-- no instance greeting

person.greet
  └── bound method ──► function + person instance
~~~

You can inspect binding explicitly:

~~~python
bound = person.greet
assert bound.__self__ is person
assert bound.__func__ is Greeter.greet
assert bound("Ada") == Greeter.greet(person, "Ada")
~~~

The final assertion demonstrates the equivalent explicit call. It is a useful debugging technique, not usually the preferred application syntax.

## 13. Invariants and object design
An invariant is a condition that should remain true throughout an object's valid lifetime. For a bank account, a non-negative balance may be an invariant. Methods should validate state transitions so callers cannot accidentally bypass the intended rules.

Do not assume a leading underscore prevents access. Python uses naming conventions and descriptors; a caller can still access `account._balance`. For stronger encapsulation of invariants, expose behavior through methods and properties, and avoid handing out mutable internal collections directly.

**Practice extension:** add a `withdraw` method. Define behavior for zero, negative, and over-balance amounts. Write tests proving failed withdrawals leave the balance unchanged. Discuss whether insufficient funds should raise a domain exception or return a result object.

**Complexity note:** attribute access and method binding are generally constant-time operations at the language level, but actual costs depend on descriptors, inheritance, and custom attribute hooks. Do not optimize these without profiling.
