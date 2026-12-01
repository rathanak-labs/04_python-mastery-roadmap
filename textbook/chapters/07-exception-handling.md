# Chapter 07 — Exception Handling

**Level:** Beginner to intermediate · **Prerequisites:** Chapters 01–06 · **Python:** 3.11+

## Learning outcomes
Explain exceptions as runtime objects, distinguish error handling from validation, use try/except/else/finally correctly, define domain exceptions, preserve causal context, and design reliable error boundaries.

## 1. Why exceptions exist
A function cannot always return a normal result. A file may not exist, a network request may time out, or input may be invalid. Exceptions provide a control-flow path for reporting failures without requiring every function to return a special error code.

An exception should describe an exceptional condition relative to the operation's contract. It should not replace ordinary branching when an outcome is expected and common.

## 2. A complete try statement

~~~python
def parse_quantity(raw: str) -> int:
    try:
        quantity = int(raw)
    except ValueError as exc:
        raise ValueError("quantity must be a whole number") from exc
    else:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        return quantity
    finally:
        print("parse attempt finished")
~~~

Walkthrough:
1. Python enters the try suite and calls int(raw).
2. If conversion raises ValueError, the matching except handler binds the exception to exc.
3. raise creates a new error with clearer domain context and from exc preserves the original cause.
4. If conversion succeeds, the else suite runs. It is not executed after an exception from the try suite.
5. finally executes whether the operation succeeds or fails after entering the try.
6. The return is still completed after finally runs.

Do not return from finally: it can suppress an exception or override a return value, hiding important behavior.

## 3. Exception hierarchy and narrow catches
Most application exceptions derive from Exception. BaseException also includes process-control exceptions such as KeyboardInterrupt and SystemExit; ordinary application code should generally not catch BaseException.

Catch the narrowest useful type. Catching Exception at a boundary can be appropriate when logging and translating an unexpected failure, but catching it deep inside a helper often hides programming errors.

~~~python
try:
    number = int(user_text)
except ValueError:
    print("Enter a valid integer.")
~~~

This is better than a bare except because it handles the failure the code expects without swallowing unrelated errors.

## 4. Define domain-specific exceptions
A domain exception communicates the meaning of a failure in your application:

~~~python
class InsufficientStockError(Exception):
    """Raised when a requested quantity exceeds available stock."""


def reserve_stock(available: int, requested: int) -> int:
    if requested > available:
        raise InsufficientStockError(
            f"requested {requested}, available {available}"
        )
    return available - requested
~~~

Callers can catch InsufficientStockError without depending on the exact implementation details of the inventory service. Keep the exception hierarchy small and meaningful.

## 5. Propagation and traceback
When an exception is raised, normal execution of the current frame stops. Python searches for a matching handler while unwinding the call stack. If none is found, the interpreter reports an uncaught exception with a traceback showing the call path.

~~~text
main()
  |
service()
  |
repository()
  | raises OSError
  |
unwind repository frame
  |
unwind service frame
  |
matching handler in main()
~~~

Use raise with no argument inside an except block to re-raise the same exception. Use raise NewError(...) from exc when translating a lower-level error into a higher-level domain error. Use from None only when intentionally suppressing displayed context.

## 6. Error boundaries and recovery
Handle an error where you can make a meaningful decision:
- A parser can report invalid syntax.
- A service can translate infrastructure errors into domain errors.
- An HTTP handler can map a known domain error to a status response.
- The process boundary can log an unexpected exception and exit safely.

Do not log and re-raise the same error at every layer; this creates duplicate logs. Log once at the boundary that has enough context to diagnose the failure.

## 7. Cleanup: finally versus context managers
finally is useful for cleanup in low-level code, but resource-owning APIs should usually expose context managers:

~~~python
with open("data.txt", encoding="utf-8") as stream:
    contents = stream.read()
~~~

The with protocol makes resource ownership visible and handles exceptions during the body. A database transaction manager may also commit on success and roll back on failure.

## 8. Common mistakes
- Bare except or except BaseException.
- Swallowing an exception and continuing with invalid state.
- Raising a generic Exception for a specific domain failure.
- Using exceptions for normal conditions that should be represented by a return value or branch.
- Losing the original cause when translating errors.
- Returning from finally.
- Logging the same exception at every layer.

## 9. Best practices and performance
Validate expected user input close to the boundary. Keep exceptions specific and documented. Avoid using exceptions for routine loop control. Exception creation and traceback capture are more expensive than ordinary branches, but correctness and clarity matter more than micro-optimizing rare failures. Do not use performance as an excuse to hide invalid state.

Use exceptions when an operation cannot fulfill its contract; use ordinary return values for normal alternative outcomes. For example, a search API might return None when “not found” is expected, but a database connection failure should raise an exception.

## 10. Language comparison
- **C:** commonly uses return codes and errno; exceptions are not native to C.
- **Java:** checked and unchecked exceptions are part of its type-system conventions; Python exceptions are generally unchecked.
- **JavaScript:** uses throw/try/catch, with different async rejection behavior.
- **PHP:** supports exceptions and errors; its Throwable hierarchy differs.

## 11. Practice lab
1. Parse an integer and distinguish invalid text from a negative value.
2. Define a domain exception for an unavailable product.
3. Chain a low-level exception into a domain-level error.
4. Write a context manager that releases a resource after a raised exception.
5. Add tests for both the success and failure paths.

**Challenge:** build a service that imports a CSV file. Translate malformed rows into a domain-specific validation report, preserve unexpected I/O failures, and ensure the file closes for every path.

## Interview check
- What is an exception object?
- Explain try/except/else/finally.
- Why catch narrow exception types?
- What is exception chaining?
- Where should an application log an exception?

## Further reading
- [Errors and exceptions tutorial](https://docs.python.org/3/tutorial/errors.html)
- [Built-in exceptions](https://docs.python.org/3/library/exceptions.html)
- [The raise statement](https://docs.python.org/3/reference/simple_stmts.html#the-raise-statement)

## 12. Line-by-line worked lab: validate and translate an error

~~~python
class InvalidQuantity(ValueError):
    pass

def parse_quantity(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise InvalidQuantity("quantity must be an integer") from exc
    if value <= 0:
        raise InvalidQuantity("quantity must be positive")
    return value

assert parse_quantity("4") == 4
~~~

1. Define a domain-specific exception that remains a ValueError subtype.
2. Define a function whose input and return annotations describe the intended contract.
3. Enter the try block and attempt integer conversion.
4. If conversion fails, bind the original exception to exc.
5. Raise a clearer domain exception and preserve the cause with from exc.
6. If conversion succeeds, check the domain invariant that quantity must be positive.
7. Return the validated integer.
8. The assertion checks the success path; add tests for "abc", "0", and "-1".

The exception path is not the normal result path. Catch InvalidQuantity at the CLI/API boundary where a useful message or HTTP response can be produced.
## Study checkpoint

**Key takeaways**
- Exceptions propagate by unwinding frames until a matching handler is found.
- Catch specific errors and translate them with causal context.
- Cleanup belongs in finally or a context manager, not a swallowed exception.

**Flashcards**
- Q: What does raise NewError(...) from exc do? A: Preserves the original cause.
- Q: When does else run in try/except/else/finally? A: Only when the try suite completes without an exception.
- Q: Should ordinary code catch BaseException? A: Generally no; it includes process-control exceptions.

**Mini quiz**
1. Why can returning from finally hide an exception?
2. Where should an application log an unexpected failure?
3. When is None a better result than an exception?


## 13. Worked execution trace: exception propagation and chaining

~~~python
class UserFacingError(Exception):
    pass


def load_port():
    raw = "not-a-port"
    try:
        return int(raw)
    except ValueError as exc:
        raise UserFacingError("configuration contains an invalid port") from exc


def start_service():
    return load_port()


try:
    start_service()
except UserFacingError as exc:
    print(type(exc).__name__)
    print(type(exc.__cause__).__name__)
~~~ 

**Why this works:** exceptions are control-flow objects. When `int(raw)` cannot convert the string, it raises `ValueError`. The handler translates that lower-level error into an application-level exception while preserving the original cause. The new exception propagates through `start_service` until the matching handler catches it.

**Execution trace**

~~~text
try block in module
  |
start_service()
  |
load_port()
  |
int("not-a-port")
  |
ValueError raised
  |
except ValueError as exc
  |
raise UserFacingError(...) from exc
  |
load_port frame unwinds
  |
start_service frame unwinds
  |
module-level except UserFacingError catches it
~~~

**Important details**
1. `except ValueError as exc` binds the raised exception object to the local name `exc`.
2. `raise UserFacingError(...)` creates and raises a new exception object.
3. `from exc` sets the explicit cause, exposed as `__cause__`.
4. The original error remains available for diagnostics rather than being discarded.
5. The outer handler catches the domain exception because its type matches.

**Why not catch every exception?** A broad handler can accidentally convert programming defects such as `AttributeError` into a misleading configuration error. Catch only failures you can interpret and handle.

## 14. Error handling decision guide
Use the following decision process:
- Is the condition a normal alternative outcome? Prefer a return value or explicit branch.
- Is the input invalid at the boundary? Validate it and provide a clear error.
- Did a lower-level operation fail in a way the current layer understands? Translate it with exception chaining.
- Can this layer recover safely? Recover here; otherwise let the exception propagate.
- Is this the process or request boundary? Log unexpected failures once, with context, and return a safe external response.

**Testing extension:** use `pytest.raises(UserFacingError)` to assert the public exception contract. Also inspect `exc.value.__cause__` to ensure the original `ValueError` remains attached. Avoid asserting full traceback text because it is often brittle across versions and environments.


## 15. Anatomy of an exception object

An exception is an object, not merely a printed error message. It carries its type and arguments and can acquire diagnostic context while propagating.

Useful attributes include args, __traceback__, __cause__, __context__, __suppress_context__, and (Python 3.11+) __notes__. The exact internal layout of exception objects and traceback frames is implementation-specific; do not rely on CPython memory layouts in application code.

~~~python
try:
    int("not-an-integer")
except ValueError as exc:
    assert exc.args
    assert exc.__traceback__ is not None
    exc.add_note("while loading the account configuration")
    assert exc.__notes__ == ["while loading the account configuration"]
~~~

A traceback links the raise site with the active call path. In CPython, traceback objects reference frames, and frames retain references to local namespaces. Keeping an exception and its traceback alive can therefore keep otherwise-unneeded objects reachable. Avoid storing exception objects indefinitely in long-lived caches or global collections.

## 16. Exception matching and handler order

Python checks handlers from top to bottom and selects the first compatible handler. A handler for a base class also matches instances of its subclasses. Therefore, put more specific handlers before broader ones.

~~~python
try:
    parse_age("unknown")
except InvalidAgeError:
    print("age is invalid")
except ValueError:
    print("some other value conversion failed")
~~~

Because InvalidAgeError subclasses ValueError, reversing these handlers makes the parent handler catch the subclass first. A broad except Exception placed first can similarly hide more specific handlers below it.

A tuple of exception classes is useful when several failures genuinely share one recovery policy:

~~~python
try:
    read_remote_value()
except (TimeoutError, ConnectionError) as exc:
    report_temporary_network_problem(exc)
~~~

## 17. Explicit cause, implicit context, and suppressed context

- Explicit cause: raise HigherLevelError(...) from exc records exc in __cause__.
- Implicit context: raising a new exception while handling another records the active exception in __context__.
- Suppressed display context: raise PublicError(...) from None suppresses implicit context in the standard traceback display. It does not erase the context object.

Use from None sparingly. It can be appropriate when lower-level details should not be exposed externally, but internal diagnostics may still need the original context.

## 18. Exception groups and except* (Python 3.11+)

Ordinary except handles one exception object at a time. ExceptionGroup represents multiple independent failures; except* handles matching subgroups.

~~~python
errors = ExceptionGroup(
    "batch failed",
    [ValueError("bad value"), TypeError("wrong type")],
)

try:
    raise errors
except* ValueError as group:
    print("value failures:", len(group.exceptions))
except* TypeError as group:
    print("type failures:", len(group.exceptions))
~~~

Multiple except* clauses can run for one raised group because each handles its matching subgroup. Unmatched exceptions remain in a residual group and continue propagating. The bound value is itself a group containing the matching exceptions. Do not mix except and except* clauses in the same try statement.

## 19. Context managers as exception-aware cleanup boundaries

A context manager's __exit__(exc_type, exc_value, traceback) method runs when execution leaves the with body, including when the body raises. A truthy return suppresses the exception; a false value or None allows it to propagate.

~~~python
class AuditScope:
    def __init__(self, events: list[str]) -> None:
        self.events = events

    def __enter__(self) -> "AuditScope":
        self.events.append("enter")
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        self.events.append("exit")
        return False
~~~

Most resource managers should not suppress exceptions: cleanup should happen, and the original failure should remain visible. For dynamic acquisition of multiple resources, contextlib.ExitStack can register cleanup as each acquisition succeeds.

## 20. Cancellation, process-control exceptions, and broad catches

KeyboardInterrupt and SystemExit inherit from BaseException, not Exception. asyncio.CancelledError is also a BaseException subclass in modern Python. Consequently, except Exception does not normally swallow these control-flow signals, while except BaseException can.

In asynchronous code, cleanup should run and cancellation should usually continue propagating. If you catch cancellation to clean up, re-raise it afterward unless the API has a deliberate cancellation policy. Swallowing cancellation can make shutdown hang or make callers believe work completed when it did not.

Avoid bare except, except BaseException, except Exception: pass, and fabricated default return values that disguise failure. A broad catch can be justified at a process or request boundary when it logs the failure and converts it into a safe response without pretending success.

## 21. Retry policy: transient failures are not all failures

Retry only when a failure is plausibly transient and the operation is safe to repeat. A timeout after sending a payment request may mean the remote system completed the payment but the response was lost. Repeating a non-idempotent operation can duplicate side effects.

A robust retry design specifies retryable exception types, idempotency guarantees, a finite attempt limit or deadline, backoff with jitter, and the final error/logging policy. Do not retry validation errors, permission failures, or programming bugs as if they were temporary network faults.

## 22. Additional labs, interview prompts, and review

**Labs**
1. Inspect args, __cause__, __context__, and __traceback__ on representative exceptions.
2. Order handlers for a subclass and its parent; predict which handler runs.
3. Compare implicit context with an explicit cause.
4. Add a note to an exception before re-raising it.
5. Handle each type in an ExceptionGroup using except*.
6. Prove context-manager cleanup runs when the body raises.
7. Design a retry policy for a read-only request and explain why it may be unsafe for a payment.

**Interview prompts**
- What information does a traceback retain, and why can retaining one keep objects alive?
- How does handler order interact with subclass matching?
- Compare __cause__ and __context__.
- What is the difference between except and except*?
- Why should cancellation generally propagate after cleanup?
- Why is retrying a timed-out write potentially dangerous?

**Flashcards**
- Q: What does raise X from Y set? A: The explicit cause, X.__cause__, to Y.
- Q: What is implicit exception context? A: The exception being handled when a new exception is raised, recorded in __context__.
- Q: Can multiple except* clauses run? A: Yes; each can handle a matching subgroup.
- Q: Does a context manager always suppress an exception? A: No; its exit method must return a truthy value.
- Q: Why not catch BaseException broadly? A: It includes process-control and cancellation signals that should usually propagate.

**Mini quiz**
1. Why should a subclass handler precede its parent-class handler?
2. Does raise NewError(...) from None erase __context__?
3. What happens to unmatched leaves in an exception group?
4. What does a false return from __exit__ mean?
5. Why can retrying a timed-out write create duplicate side effects?

**Challenge:** implement a batch importer that collects row-validation failures into an ExceptionGroup, handles expected row errors separately from filesystem failures, adds diagnostic notes, and guarantees cleanup. Explain which failures are recoverable and which should propagate.

**Official references**
- [Built-in exceptions and exception groups](https://docs.python.org/3/library/exceptions.html)
- [The raise statement and exception chaining](https://docs.python.org/3/reference/simple_stmts.html#the-raise-statement)
- [The try statement and except*](https://docs.python.org/3/reference/compound_stmts.html#the-try-statement)
- [contextlib and ExitStack](https://docs.python.org/3/library/contextlib.html)
- [asyncio exceptions and cancellation](https://docs.python.org/3/library/asyncio-exceptions.html)
