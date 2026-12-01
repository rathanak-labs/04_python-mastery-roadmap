# Chapter 11 — Type Hints

**Level:** Intermediate · **Prerequisites:** Chapters 01–10 · **Python:** 3.11+

## Learning outcomes
Use annotations to communicate contracts, model optional/union values, choose collection and callable types, define structural protocols, introduce generics, and understand the boundary between static analysis and runtime validation.

## 1. Why type hints exist
Dynamic typing makes Python flexible, but large programs need help communicating what values a function expects and returns. Type hints add machine-readable metadata that editors, linters, and static type checkers can use. They improve navigation and refactoring confidence; they do not replace tests or runtime validation.

## 2. Basic annotations

~~~python
def greeting(name: str) -> str:
    return f"Hello, {name}"

def average(values: list[float]) -> float:
    if not values:
        raise ValueError("values cannot be empty")
    return sum(values) / len(values)
~~~

Annotations describe the intended contract. Python normally does not reject a call simply because the caller passes the wrong type. The runtime may execute until an operation fails, or it may accept a value that happens to support the needed operation.

## 3. Union and optional values
A union describes alternatives. In modern Python, int | None means the value may be an integer or None:

~~~python
def find_user(user_id: int) -> str | None:
    if user_id == 1:
        return "Ada"
    return None

name = find_user(2)
if name is not None:
    print(name.upper())
~~~

The explicit None check narrows the value for static analysis and makes the branch clear. Avoid using Optional when a value is not actually optional.

## 4. Collection and mapping types
Use list[str] for a mutable list of strings, tuple[int, str] for a fixed-shape tuple, dict[str, int] for a mapping, and set[str] for unique strings. When a function only needs to read a sequence, collections.abc.Sequence may communicate a broader contract than list.

Prefer interfaces that express required behavior over concrete types when appropriate.

## 5. Structural typing with Protocol
Python's duck typing says that an object can be used if it provides the needed behavior. typing.Protocol lets a static type checker describe that structural contract:

~~~python
from typing import Protocol

class SupportsSave(Protocol):
    def save(self, value: str) -> None:
        ...

def persist(repository: SupportsSave, value: str) -> None:
    repository.save(value)
~~~

A class does not need to inherit SupportsSave to satisfy the protocol structurally. This is useful for dependency inversion and test doubles. A Protocol is not automatically a runtime validator; runtime-checkable protocols provide limited runtime checks and should not be confused with full schema validation.

## 6. Generics
A generic function can preserve a relationship between input and output types:

~~~python
from typing import TypeVar

T = TypeVar("T")

def first(items: list[T]) -> T:
    if not items:
        raise ValueError("items cannot be empty")
    return items[0]
~~~

The type variable means the returned item has the same element type as the input list. Generics become useful in reusable containers, utility functions, repositories, and APIs. Do not make a simple function generic if it adds no useful contract.

## 7. Runtime validation is a separate concern
Annotations are not a security boundary. External JSON, HTTP request bodies, environment variables, and database rows must be parsed and validated at runtime. Use explicit checks or a validation library where appropriate. Static typing can prevent many developer mistakes; it cannot prove that an untrusted client sent valid data.

## 8. What happens internally
Annotations are stored as metadata on functions/classes according to Python's annotation evaluation rules and version. Static analyzers inspect source and infer relationships; they do not need to run the program. Tools may differ in strictness and supported typing features. Avoid dynamic annotation expressions that are difficult for tooling to interpret.

## 9. Common mistakes
- Assuming annotations enforce runtime types.
- Using Any everywhere, which removes much of the checking benefit.
- Marking a value optional when it is never None.
- Choosing concrete list when an API only needs Sequence or Iterable.
- Using Protocol as a runtime schema validator.
- Overengineering generic types before a real reuse requirement exists.

## 10. Best practices
Annotate public function inputs and returns first. Use precise types for domain boundaries. Keep Any localized and documented. Run a static checker in CI and agree on its configuration. Keep runtime validation at trust boundaries. Type hints should make code easier to understand, not create an unreadable type puzzle.

## 11. Language comparison
- **C:** static types are part of compilation and ABI; Python hints are generally optional metadata for tools.
- **Java:** Java generics and interfaces are checked by the compiler; Python's checker runs separately from normal execution.
- **JavaScript:** TypeScript adds a static type system over JavaScript; Python typing serves a related development-time role but does not transpile Python.
- **PHP:** PHP supports declarations and runtime checks; Python annotations are not normally enforced by the interpreter.

## 12. Practice lab
1. Annotate a small module's public API.
2. Add None to a return union and handle it safely.
3. Define a Protocol for a repository and implement two compatible classes.
4. Write a generic first-item function.
5. Introduce one deliberate type error and observe the static checker's diagnostic.

**Challenge:** type a small service layer using Protocol-based dependencies, explicit result/exception contracts, and a static checker. Keep external input validation separate from type annotations.

## Interview check
- Do type hints validate values at runtime?
- What is the difference between nominal and structural typing?
- When would you use Protocol?
- What is a TypeVar?
- Why prefer Sequence over list in some function signatures?

## Further reading
- [typing module](https://docs.python.org/3/library/typing.html)
- [PEP 484: Type Hints](https://peps.python.org/pep-0484/)
- [PEP 544: Protocols](https://peps.python.org/pep-0544/)
- [Python typing specification](https://typing.python.org/en/latest/)

## 13. Line-by-line worked lab: type a structural dependency

~~~python
from typing import Protocol

class Sender(Protocol):
    def send(self, message: str) -> None:
        ...

def notify(sender: Sender, message: str) -> None:
    sender.send(message)
~~~

1. Protocol is imported to describe structural behavior for static type checking.
2. Sender declares the method shape a caller requires.
3. The ellipsis is a placeholder body; it does not implement sending.
4. notify accepts any object that provides a compatible send method.
5. The call is checked by a type checker against the protocol contract.

A class need not inherit Sender to satisfy it structurally. Runtime hints do not prove that an arbitrary external object is safe; validate untrusted values at runtime.
## Study checkpoint

**Key takeaways**
- Type hints communicate intended contracts to tools and readers.
- Protocol enables structural typing without requiring inheritance.
- External data still needs runtime validation.

**Flashcards**
- Q: Do annotations automatically validate calls? A: No, not by default.
- Q: What does Protocol describe? A: A structural set of required operations.
- Q: Why use TypeVar? A: To preserve a relationship between input and output types.

**Mini quiz**
1. When is Sequence preferable to list?
2. What does Any do to static checking?
3. Why is a Protocol not a JSON schema validator?


## 14. Worked execution trace: annotations are metadata, not runtime guards

~~~python
def repeat_text(value: str, times: int) -> str:
    return value * times


print(repeat_text("ha", 3))
print(repeat_text.__annotations__)
print(repeat_text("ha", "three"))
~~~

The first call returns `hahaha`. The annotations are available as function metadata, but Python does not automatically enforce them. The third call reaches the multiplication operation with a string multiplier and raises a `TypeError`; that failure comes from the operation, not from annotation checking.

**Inspecting the contract**

~~~python
assert repeat_text.__annotations__["value"] is str
assert repeat_text.__annotations__["times"] is int
assert repeat_text.__annotations__["return"] is str
~~~

**Execution model**
1. Executing `def` creates a function object and associates annotation metadata with it.
2. Calling the function binds arguments to parameter names.
3. The interpreter executes the function body without automatically invoking a static type checker.
4. A separate tool such as mypy or Pyright can analyze the source and report that the third call violates the declared contract.

**Boundary rule:** annotations help developers reason about trusted program code. They do not validate JSON, HTTP payloads, environment variables, or database values. Parse and validate external data before treating it as a domain object.

**Practice extension:** run a static checker on the example, observe the diagnostic, then add a runtime validation function for untrusted input. Explain why the static check and runtime check protect different boundaries.


## 15. Any, object, and unknown values

`Any` means the type checker should permit operations without checking their compatibility. It is an escape hatch: values typed as `Any` can flow into and out of almost any type without useful diagnostics.

`object` means any Python object, but it does not promise that a particular operation is supported. A value typed as `object` must be narrowed or checked before using type-specific operations.

~~~python
from typing import Any

def unchecked(value: Any) -> str:
    return value.upper()  # accepted by a checker, may fail at runtime

def safe_description(value: object) -> str:
    if isinstance(value, str):
        return value.upper()
    return repr(value)
~~~

Use `object` for values whose type is genuinely unknown but should remain type-safe. Use `Any` only at dynamic boundaries or when a library's typing is incomplete, and contain it as close to that boundary as possible.

## 16. Callable types and callback contracts

Use `Callable` when a function accepts another callable. Its parameter list and return type describe the callback contract.

~~~python
from collections.abc import Callable

def apply_twice(
    operation: Callable[[int], int],
    value: int,
) -> int:
    return operation(operation(value))
~~~

`Callable[[int], int]` means a callable accepting one integer argument and returning an integer. For callbacks with complex signatures, overloaded call behavior, or generic relationships, a Protocol with a `__call__` method can express a richer contract.

Remember that a callable can be a function, bound method, or callable instance; the contract is about the call behavior, not the object's concrete class.

## 17. TypedDict, Literal, and domain-specific values

A normal `dict[str, object]` says little about which keys are expected. `TypedDict` describes a dictionary with a known set of string keys and per-key value types.

~~~python
from typing import NotRequired, TypedDict

class UserPayload(TypedDict):
    user_id: int
    name: str
    nickname: NotRequired[str]
~~~

A TypedDict is a static description; at runtime the value is still an ordinary dictionary. Validate external JSON before treating it as a `UserPayload`.

`Literal` restricts a value to specific constants:

~~~python
from typing import Literal

Mode = Literal["read", "write"]

def open_mode(mode: Mode) -> None:
    ...
~~~

`NewType` can distinguish semantically different values that share the same runtime representation:

~~~python
from typing import NewType

UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)
~~~

Static tools treat these as distinct nominal types, helping prevent accidental interchange. At runtime, a NewType call returns the original value; it does not create a wrapper object or validate the integer.

## 18. Type aliases, Final, and ClassVar

A type alias gives a reusable name to a type expression. On Python 3.11, a conventional alias is assigned directly:

~~~python
Coordinates = tuple[float, float]
UserRecord = dict[str, str | int]
~~~

`Final` tells static tools that a name should not be reassigned (or overridden, depending on context). `ClassVar` marks a class-level attribute rather than a per-instance dataclass field.

~~~python
from typing import ClassVar, Final

DEFAULT_TIMEOUT: Final[float] = 3.0

class Counter:
    instances: ClassVar[int] = 0
~~~

These are primarily static contracts. Python does not generally prevent reassignment or mutation at runtime because of these annotations.

## 19. TypeVar, bounds, constraints, and generic classes

A `TypeVar` expresses a relationship between positions in a type signature. It can be unconstrained, bounded by a base type or protocol, or constrained to a finite set of types.

~~~python
from typing import TypeVar

T = TypeVar("T")
Number = TypeVar("Number", int, float)
Comparable = TypeVar("Comparable", bound="SupportsLessThan")
~~~

- An unconstrained `T` can represent one consistent type chosen for a call.
- A constrained type variable must resolve to one of its listed constraints.
- A bounded type variable can be any subtype of its upper bound.

A generic class carries a type parameter across its attributes and methods:

~~~python
from typing import Generic, TypeVar

T = TypeVar("T")

class Box(Generic[T]):
    def __init__(self, value: T) -> None:
        self.value = value

    def get(self) -> T:
        return self.value
~~~

A `Box[int]` communicates that its value is an integer; a `Box[str]` communicates that its value is a string. The generic parameter is a static relationship, not automatic runtime enforcement.

## 20. ParamSpec and decorators that preserve signatures

A decorator that accepts and forwards arbitrary arguments should preserve the wrapped callable's parameter types. `ParamSpec` captures a callable's parameter specification; `TypeVar` captures its return type.

~~~python
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

def logged(function: Callable[P, R]) -> Callable[P, R]:
    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper
~~~

Without ParamSpec, a decorator often degrades the wrapped function's static signature to `Callable[..., Any]`. ParamSpec helps preserve the argument contract through the wrapper. It does not change the runtime argument-binding rules.

For decorators that add or remove a leading parameter, `Concatenate` can model that transformation. Use these tools when building reusable decorator libraries; avoid introducing them into a one-off wrapper if a simpler annotation remains clear.

## 21. Overloads and implementation contracts

`@overload` lets a function publish multiple call signatures to static tools while keeping one runtime implementation.

~~~python
from typing import overload

@overload
def parse_value(value: str) -> int: ...

@overload
def parse_value(value: bytes) -> int: ...

def parse_value(value: str | bytes) -> int:
    return int(value)
~~~

Overload declarations do not create multiple runtime functions. They describe accepted call relationships; the final implementation must support all declared overloads. Type checkers verify callers against overload signatures and inspect the implementation for compatibility.

Use overloads when the return type depends on the input shape in a way a union alone cannot express. Avoid overloads that differ only in details that do not help callers.

## 22. Type narrowing and user-defined guards

A type checker can narrow a union after a test such as `isinstance`, `is None`, membership checks, or a recognized predicate.

~~~python
def render(value: str | bytes) -> str:
    if isinstance(value, bytes):
        value = value.decode("utf-8")
    return value.upper()
~~~

For reusable predicates, `TypeGuard` can tell a checker that a true result narrows the argument to a more specific type:

~~~python
from typing import TypeGuard

def is_string_list(value: list[object]) -> TypeGuard[list[str]]:
    return all(isinstance(item, str) for item in value)
~~~

A guard's annotation is a promise to the type checker. The implementation must actually establish the claimed condition. A false or incomplete predicate can make later code unsound.

Python 3.13 adds `TypeIs` in the standard typing module; for Python 3.11/3.12, use the supported typing_extensions version if that feature is needed. Do not write version-specific imports without accounting for the project's minimum Python version.

## 23. Protocols, variance, and substitutability

Protocols express structural contracts. A read-only protocol can often be safely covariant in its produced type; a mutable container generally cannot be covariant because callers could write an incompatible value through a wider reference.

~~~python
from typing import Protocol, TypeVar

T_co = TypeVar("T_co", covariant=True)

class Reader(Protocol[T_co]):
    def read(self) -> T_co:
        ...
~~~

Variance describes how subtyping relationships between type arguments affect the relationship between parameterized types:

- **Covariant:** a subtype argument can be substituted in the same direction, appropriate for producers.
- **Contravariant:** the direction reverses, appropriate for consumers.
- **Invariant:** neither direction is allowed, common for mutable containers.

Use variance only when the abstraction's operations justify it. Incorrect variance declarations weaken the model of safe substitution. A protocol with both reading and writing generally cannot be covariant in the same type parameter.

## 24. Annotated, Self, and runtime annotation behavior

`Annotated[T, metadata]` attaches metadata to a type while retaining the underlying type `T` for tools that do not interpret that metadata.

~~~python
from typing import Annotated

Port = Annotated[int, "TCP port in the range 1..65535"]
~~~

The string here is illustrative metadata, not a validator. Frameworks may define their own metadata conventions; plain Python does not automatically enforce them.

`Self` (Python 3.11+) represents the current class in method signatures, especially fluent methods and alternative constructors:

~~~python
from typing import Self

class Query:
    def where(self, condition: str) -> Self:
        self.condition = condition
        return self
~~~

Annotation evaluation has evolved across Python versions. In Python 3.11, annotations are normally evaluated when the definition executes unless postponed with `from __future__ import annotations`; postponed annotations are stored in a stringized form. Newer Python versions continue evolving lazy annotation evaluation. When a framework needs evaluated hints, prefer `typing.get_type_hints` over assuming the raw `__annotations__` representation. Be aware that evaluating forward references may require the correct global and local namespaces.

Do not evaluate untrusted annotation expressions as if they were harmless data. Annotation metadata is not a security boundary.

## 25. Static checking workflow and project policy

Type hints become most valuable when the team runs a checker consistently. Common choices include mypy and Pyright; they have overlapping goals but may differ in inference, defaults, and supported features.

A practical workflow:

1. Set the supported Python version and checker configuration in project metadata/configuration.
2. Start with public module boundaries and high-value domain logic.
3. Run the checker locally and in continuous integration.
4. Treat new errors as part of code review, not as optional cleanup.
5. Keep third-party stubs and dependency versions deliberate.
6. Use strictness incrementally rather than hiding errors with broad `Any` or blanket ignores.
7. Add runtime validation for untrusted input regardless of static-checker coverage.

A `# type: ignore` should be narrow, justified, and preferably tied to a specific diagnostic code. Comments such as "type: ignore because it is hard" conceal defects and make future maintenance harder.

## 26. Debugging type errors

When a checker reports an error:

1. Read the complete diagnostic, including the expression and inferred types.
2. Identify the type the checker inferred and the type the operation requires.
3. Check whether the value can actually be None or another union member.
4. Narrow the value with a real runtime check rather than an unsafe cast.
5. Decide whether the function signature is too narrow or the caller is incorrect.
6. If a cast is necessary, document the invariant that makes it safe.
7. Re-run the checker and tests after the smallest correction.

`cast(T, value)` changes the type a static checker assumes; it does not convert or validate the runtime value. Prefer narrowing and parsing over casting.

## 27. Performance, readability, and when not to add types

Annotations have a small runtime metadata footprint, but static type checking happens as a separate development tool and does not add a runtime check to every function call. The largest costs are often human: complex aliases, deeply nested generics, and overuse of advanced typing features can make code harder to read.

Type public boundaries, domain models, and complicated data transformations. Consider leaving obvious local variables unannotated when inference is clear. Do not force every expression to have an explicit annotation. Optimize for useful contracts and maintainability, not annotation count.

## 28. Extended labs, interview prompts, flashcards, quiz, and challenge

**Labs**
1. Refactor a function typed with `Any` to use `object` and explicit narrowing.
2. Define a TypedDict for an external payload, then write a runtime parser that validates every field.
3. Implement a generic `Box[T]` and test its static behavior with two types.
4. Write a decorator using ParamSpec and TypeVar; verify that a checker preserves its wrapped signature.
5. Define overloads for a function whose return type depends on a literal argument.
6. Create a Protocol for a read-only repository and implement it with two unrelated classes.
7. Use TypeGuard to validate a list of strings, and test empty and mixed lists.
8. Introduce one safe and one unsafe cast; explain the runtime difference.

**Interview prompts**
- How do `Any` and `object` differ?
- Why do type hints not validate external JSON?
- What relationship does a TypeVar express?
- When is a Protocol better than a base class?
- Why is a mutable generic container usually invariant?
- What does ParamSpec preserve in a decorator?
- How do overload declarations differ from runtime dispatch?
- What does cast do—and what does it not do?
- What are the risks of evaluating annotations?

**Flashcards**
- Q: What does Any mean to a checker? A: Permit operations without normal type checking.
- Q: What does object mean? A: Any Python object, but operations require narrowing.
- Q: What does TypedDict describe? A: A dictionary shape with named keys and per-key types.
- Q: Does NewType create a runtime wrapper? A: No, it returns the original value at runtime.
- Q: What does ParamSpec preserve? A: A callable's parameter specification through higher-order functions.
- Q: What does cast do? A: Changes the static assumption; it does not validate or convert the value.
- Q: What is variance? A: How subtyping of type arguments affects subtyping of parameterized types.

**Mini quiz**
1. Why is object safer than Any for unknown input?
2. Why does a TypedDict still need runtime parsing at a trust boundary?
3. What is the difference between a constrained and bounded TypeVar?
4. Why can a decorator using Callable[..., Any] lose useful signature information?
5. Why is a TypeGuard implementation responsible for proving its claim?
6. What happens at runtime when a NewType is called?
7. Why is a type: ignore comment not a runtime fix?

**Challenge — typed service boundary:** build a small service that accepts untrusted mapping data, validates it into a TypedDict or dataclass domain object, calls a Protocol-based repository, and returns a typed result. Add a generic in-memory repository, a decorator that preserves signatures with ParamSpec, and static-checker tests. Demonstrate that malformed external data is rejected at runtime even though the static types are correct.

**Official references**
- [typing module](https://docs.python.org/3/library/typing.html)
- [Python typing specification](https://typing.python.org/en/latest/)
- [PEP 484 — Type Hints](https://peps.python.org/pep-0484/)
- [PEP 544 — Protocols](https://peps.python.org/pep-0544/)
- [PEP 589 — TypedDict](https://peps.python.org/pep-0589/)
- [PEP 612 — ParamSpec](https://peps.python.org/pep-0612/)
- [PEP 647 — TypeGuard](https://peps.python.org/pep-0647/)
