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
