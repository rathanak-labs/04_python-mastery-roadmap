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


## 14. Object construction: __new__ before __init__

It is useful to separate two ideas that beginner explanations often merge:

- **Creation/allocation:** obtain an instance object.
- **Initialization:** configure that instance's state.

For ordinary user-defined classes, calling the class delegates to its metaclass (usually type). The normal construction path calls __new__ to obtain an instance and, if the returned object is an instance of the class being called, calls __init__ to initialize it.

~~~python
class Ticket:
    def __new__(cls, code: str):
        print("allocate", cls.__name__)
        return super().__new__(cls)

    def __init__(self, code: str) -> None:
        print("initialize", code)
        self.code = code


ticket = Ticket("A-17")
assert ticket.code == "A-17"
~~~

Expected output:

~~~text
allocate Ticket
initialize A-17
~~~

cls is the class being constructed. super().__new__(cls) delegates allocation to the next implementation in the method resolution order. __init__ receives the already-created instance as self; it must return None. Returning a different value from __init__ raises TypeError.

Most application classes should not override __new__. It is useful for immutable types, controlled instance creation, or specialized construction patterns. Use __init__ for normal state initialization. This two-stage distinction is similar to separating allocation and initialization in lower-level languages, but Python's class-call machinery coordinates the steps.

## 15. Attribute lookup: instance, class, and descriptors

Attribute lookup is not simply "check the instance, then check the class." Descriptors can take precedence.

For the default instance lookup path, the important order is:

1. A **data descriptor** found on the class (for example, a property with a setter).
2. The instance namespace, commonly obj.__dict__.
3. A **non-data descriptor** or ordinary class attribute.
4. If normal lookup fails, __getattr__ may provide a fallback.

A data descriptor defines __set__ and/or __delete__ in addition to __get__. A function stored on a class is a non-data descriptor: its __get__ behavior creates a bound method when accessed through an instance. A property is a data descriptor.

~~~python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value


room = Temperature(21.0)
room.__dict__["celsius"] = 999.0
assert room.celsius == 21.0
~~~

The direct dictionary entry does not override the property because the property's data-descriptor behavior takes precedence. This example is for understanding lookup, not a recommendation to mutate __dict__ directly.

**Memory and lookup picture**

~~~text
Temperature class
  |-- celsius property (data descriptor)
  |       |
  |       +-- getter / setter
  |
room instance
  |-- __dict__
        |-- _celsius = 21.0
        |-- celsius = 999.0  (shadowed by property)

room.celsius
      |
      v
property data descriptor
      |
      v
getter reads room._celsius
~~~

__getattribute__ is the central hook for attribute access; overriding it carelessly can cause infinite recursion. Use __getattr__ when a fallback for missing attributes is sufficient. For most application code, ordinary attributes and properties are clearer than custom lookup hooks.

## 16. Instance, class, and static methods

The three common method forms communicate different relationships:

~~~python
class User:
    default_role = "reader"

    def __init__(self, name: str, role: str) -> None:
        self.name = name
        self.role = role

    def describe(self) -> str:
        return f"{self.name}: {self.role}"

    @classmethod
    def guest(cls, name: str) -> "User":
        return cls(name, cls.default_role)

    @staticmethod
    def normalize_name(name: str) -> str:
        return name.strip().title()


guest = User.guest("  ada  ")
assert guest.describe() == "ada: reader"
assert User.normalize_name("  grace hopper ") == "Grace Hopper"
~~~

- An **instance method** receives the instance as its first argument by binding.
- A **class method** receives the class as its first argument. It is useful for alternative constructors and behavior that should respect subclasses.
- A **static method** receives no automatic instance or class argument. It is a function placed in the class namespace because it conceptually belongs near that class.

Why use classmethod for guest? If a subclass calls SpecialUser.guest(...), cls refers to SpecialUser, so cls(...) constructs the subclass. A hard-coded User(...) would not preserve that polymorphic behavior.

Do not use staticmethod merely to hide a general utility function inside a class. If the function has no conceptual relationship to the class, a module-level function is often clearer.

## 17. Inheritance, C3 MRO, and cooperative super()

Python's method resolution order (MRO) defines the order used to search base classes. For multiple inheritance, Python uses C3 linearization. It preserves local base-class ordering and a consistent monotonic order where possible; inconsistent hierarchies are rejected when the class is created.

~~~python
class Root:
    def label(self) -> str:
        return "root"


class Left(Root):
    def label(self) -> str:
        return "left -> " + super().label()


class Right(Root):
    def label(self) -> str:
        return "right -> " + super().label()


class Combined(Left, Right):
    def label(self) -> str:
        return "combined -> " + super().label()


assert Combined.mro() == [Combined, Left, Right, Root, object]
assert Combined().label() == "combined -> left -> right -> root"
~~~

super() does not simply mean "call my parent." It means "continue lookup after the current class in this instance's MRO." That distinction is why Left can continue to Right when used in Combined, rather than jumping directly to Root.

**Cooperative inheritance rules**
- Every participating implementation should call super() consistently.
- Method signatures must be compatible across the cooperative chain.
- A method should not silently skip the next implementation.
- Keep multiple inheritance focused on compatible behavior, often mixins.
- Inspect ClassName.mro() when behavior is surprising.

If a hierarchy is difficult to explain, composition may be the better design. Do not force unrelated classes into a shared inheritance tree merely to reuse implementation.

## 18. Properties, invariants, and encapsulation

A property lets a public attribute-like interface be backed by methods. It can validate assignments, compute a value, or preserve compatibility while an implementation changes.

~~~python
class Rectangle:
    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def width(self) -> float:
        return self._width

    @width.setter
    def width(self, value: float) -> None:
        if value <= 0:
            raise ValueError("width must be positive")
        self._width = value

    @property
    def height(self) -> float:
        return self._height

    @height.setter
    def height(self, value: float) -> None:
        if value <= 0:
            raise ValueError("height must be positive")
        self._height = value
~~~

The property protects the invariant that dimensions stay positive. area is derived state, so callers cannot accidentally store a stale area after changing a dimension.

A leading underscore is a convention, not access control. Double-leading-underscore name mangling reduces accidental name collisions in subclasses; it is not a security boundary. Encapsulation in Python is mainly about clear public APIs, controlled mutation, and documented conventions.

Avoid properties that perform network requests, write to databases, or unexpectedly mutate large amounts of state. Attribute access looks cheap and simple to a caller; expensive actions are usually better represented by explicit methods such as load_report() or save().

## 19. Dataclasses: generated behavior and limits

Dataclasses reduce repetitive record code, but they do not remove the need to design invariants.

~~~python
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class LineItem:
    sku: str
    quantity: int
    tags: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.sku:
            raise ValueError("sku is required")
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")


item = LineItem("BOOK-1", 2)
~~~

- @dataclass generates methods such as __init__ and __repr__ according to its options.
- default_factory creates a fresh mutable default for each instance.
- frozen=True prevents ordinary reassignment of dataclass fields after initialization.
- slots=True requests slot-based instance storage and can reduce per-instance dictionary overhead in suitable designs.
- __post_init__ is called by the generated initializer and can enforce simple invariants.

Important limits:
- Type annotations are not runtime type validation. The example still needs explicit checks for quantity.
- Frozen is shallow: item.tags.append("fragile") can still mutate the list held by a frozen instance.
- Slots affect inheritance and dynamic attribute behavior; check compatibility before applying them broadly.
- Dataclasses are excellent for records and value-like objects, but a large set of methods and complex lifecycle behavior may call for a regular class.

## 20. Testing object behavior and choosing a design

Test observable behavior and invariants rather than relying on private implementation details.

~~~python
def test_withdrawal_failure_does_not_change_balance():
    account = BankAccount("Ada", 100)

    try:
        account.withdraw(150)
    except ValueError:
        pass
    else:
        raise AssertionError("expected insufficient-funds error")

    assert account.balance == 100
~~~

The test checks an important state-transition property: a rejected operation leaves the object unchanged. In a real test suite, use the project's test framework and an exception assertion helper such as pytest.raises.

**Design decision guide**
- Choose a **function** for a stateless transformation.
- Choose a **dataclass** for a mostly-data record with straightforward invariants.
- Choose a **regular class** when state transitions, lifecycle, or behavior need a cohesive interface.
- Choose **composition** when an object needs a collaborator that can be replaced or tested independently.
- Choose **inheritance** when a subtype genuinely honors the behavioral contract of its base class.
- Choose a **descriptor** when reusable attribute access behavior is needed across multiple classes; otherwise prefer properties.

Object-oriented syntax does not change the complexity of the algorithm. If Cart.total() loops through n items, it is O(n) time regardless of whether the loop lives in a method or a function. Additional objects and indirection consume memory and can make debugging harder, so use the simplest abstraction that protects the domain's invariants.

## 21. Additional labs, interview prompts, flashcards, and references

**Labs**
1. Implement withdraw() for BankAccount; test invalid, zero, exact-balance, and over-balance cases.
2. Implement Temperature with a validating property and test the absolute-zero boundary.
3. Build a three-class cooperative mixin hierarchy. Print the MRO and trace every super() call.
4. Compare a dataclass record with a regular class that validates state transitions.
5. Inject a fake repository into a service object and test it without disk or network access.
6. Create a descriptor that validates positive numeric values, then compare it with a property.

**Interview prompts**
- What is the difference between __new__ and __init__?
- What does a function's descriptor behavior do when accessed through an instance?
- What is the difference between a data descriptor and a non-data descriptor?
- Why can a property override a same-named entry in an instance dictionary?
- What does super() actually search?
- What problem does C3 linearization solve?
- What are the differences between instance, class, and static methods?
- Why is frozen=True not deep immutability?
- When is composition preferable to inheritance?

**Flashcards**
- Q: What does __new__ do? A: It participates in obtaining the instance object before initialization.
- Q: What does __init__ do? A: It initializes an already-created instance and returns None.
- Q: What is a data descriptor? A: A descriptor defining __set__ and/or __delete__ in addition to __get__.
- Q: What does a bound method retain? A: The underlying function and the instance it is bound to.
- Q: What does super() mean? A: Continue attribute lookup after the current class in the instance's MRO.
- Q: What does default_factory prevent? A: Accidental sharing of one mutable default between instances.
- Q: Does a frozen dataclass deeply freeze its fields? A: No; referenced mutable objects can still mutate.

**Mini quiz**
1. Why does __init__ not allocate the instance?
2. Which wins in normal lookup: a property data descriptor or an instance dictionary entry with the same name?
3. Why can super() in one mixin call a sibling class in a multiple-inheritance hierarchy?
4. Why might a property be a poor place for a database write?
5. What can still change inside a frozen dataclass?
6. If a method performs an O(n) loop, does making it a class method improve its asymptotic complexity?

**Challenge — inventory domain model:** implement Product, StockItem, and InventoryService. Keep domain invariants explicit, use composition for the repository, inject a fake repository in tests, and decide whether any inheritance is justified. Include tests for rejected state transitions and explain the public API.

**Official references**
- [Data model: object creation and customization](https://docs.python.org/3/reference/datamodel.html#customizing-class-creation)
- [Data model: implementing descriptors](https://docs.python.org/3/reference/datamodel.html#implementing-descriptors)
- [Descriptor HOWTO](https://docs.python.org/3/howto/descriptor.html)
- [Method Resolution Order (MRO) and C3](https://docs.python.org/3/howto/mro.html)
- [Built-in super()](https://docs.python.org/3/library/functions.html#super)
- [classmethod and staticmethod](https://docs.python.org/3/library/functions.html#classmethod)
- [dataclasses](https://docs.python.org/3/library/dataclasses.html)
- [Python tutorial: classes](https://docs.python.org/3/tutorial/classes.html)
