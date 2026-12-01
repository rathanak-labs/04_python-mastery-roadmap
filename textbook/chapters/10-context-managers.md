# Chapter 10 — Context Managers

**Level:** Intermediate · **Prerequisites:** Chapters 01–09 · **Python:** 3.11+

## Learning outcomes
Explain deterministic resource cleanup, use the with statement, implement __enter__/__exit__, create generator-based context managers, understand exception suppression, and apply context managers to files, locks, transactions, and temporary state.

## 1. Why context managers exist
Some operations have a beginning and an end: open/close a file, acquire/release a lock, begin/commit a transaction, create/remove a temporary directory. If cleanup is scattered across many return and exception paths, it is easy to forget one.

A context manager packages setup and teardown into a reusable protocol. The with statement makes the lifetime boundary visible in the code.

## 2. The with statement

~~~python
with open("notes.txt", "w", encoding="utf-8") as stream:
    stream.write("hello\n")
~~~

Python evaluates the context expression, calls its __enter__ method, binds the result to stream, executes the suite, and calls __exit__ when leaving the suite. Exit runs when the body completes normally or raises. If __enter__ itself fails, __exit__ is not called because entry did not complete.

## 3. Implement the protocol

~~~python
class ManagedResource:
    def __enter__(self):
        print("acquire")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print("release")
        return False

with ManagedResource() as resource:
    print("work")
~~~

Expected order:
1. acquire
2. work
3. release

The three arguments to __exit__ describe an exception if one is propagating; they are None when the body completed normally. Returning False (or another falsey value) means do not suppress the exception. Returning a truthy value suppresses it. Suppression should be rare and explicit.

## 4. Generator-based context manager

~~~python
from contextlib import contextmanager

@contextmanager
def managed_value(value):
    print("acquire")
    try:
        yield value
    finally:
        print("release")

with managed_value("resource") as resource:
    assert resource == "resource"
~~~

The decorated generator must yield exactly once for a normal single-use context manager. Code before yield is setup; code after yield is teardown. The finally suite runs if the body raises, allowing cleanup.

## 5. Exception flow
When the body raises, the exception is passed to __exit__. The manager can inspect the exception type/value/traceback and decide whether to suppress it. Most resource managers should clean up and allow the exception to propagate.

~~~text
enter resource
     |
run with-body
     |
  success? -------- no
     |              |
     v              v
exit(None...)    exit(exception...)
     |              |
cleanup          cleanup
     |              |
continue         re-raise unless suppressed
~~~

## 6. Real-world uses
- Files: close streams and flush buffers.
- Locks: release mutual-exclusion locks.
- Database transactions: commit on success and roll back on failure, according to the library's contract.
- Temporary directories: remove temporary data.
- Decimal local contexts: scope arithmetic settings.
- Mock patches in tests: restore replaced behavior.
- Timing/tracing: measure a block's duration and record it.

Context managers are not limited to resources. They are useful whenever setup and teardown must be paired reliably.

## 7. Common mistakes
- Acquiring a resource before the with block, then forgetting cleanup if entry fails.
- Returning True from __exit__ unintentionally and swallowing exceptions.
- Assuming __exit__ runs if __enter__ fails.
- Yielding multiple times from a single-use contextmanager generator.
- Keeping a lock held longer than necessary.
- Assuming every database library commits automatically on context exit; read that library's exact contract.

## 8. Best practices and when to use
Use with whenever an API provides a context manager for a resource. Keep the body as short as practical so locks and transactions are not held unnecessarily. Prefer contextlib helpers over hand-written protocol classes for simple cases. Do not use a context manager merely to wrap a single assignment with no cleanup or scoped behavior.

## 9. Performance and correctness
The protocol adds method calls around the body, generally negligible compared with the safety of reliable cleanup. The critical performance issue is often the lifetime of the resource: a lock held too long reduces concurrency; a transaction held too long increases contention. Scope resource ownership intentionally.

## 10. Language comparison
- **C:** cleanup often uses goto-based cleanup paths or disciplined manual close calls.
- **Java:** try-with-resources has a similar deterministic cleanup role.
- **JavaScript:** try/finally and using declarations provide cleanup patterns, with different runtime details.
- **PHP:** try/finally and resource wrappers provide analogous cleanup, while Python's protocol is generalized across objects.

## 11. Practice lab
1. Use with to write and read a file.
2. Implement a context manager that prints entry/exit.
3. Raise an exception inside the block and verify cleanup runs.
4. Use contextlib.contextmanager to manage a temporary setting.
5. Implement a lock-protected critical section and keep the lock scope minimal.

**Challenge:** write a transaction context manager for a small SQLite example. Commit after successful work and roll back on failure; test both outcomes and document the exact connection/transaction semantics.

## Interview check
- What methods make a context manager?
- What are the three __exit__ arguments?
- When is an exception suppressed?
- Why is cleanup more reliable than relying on garbage collection?
- What happens if __enter__ raises?

## Further reading
- [The with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement)
- [contextlib](https://docs.python.org/3/library/contextlib.html)
- [PEP 343: The with statement](https://peps.python.org/pep-0343/)

## 12. Line-by-line worked lab: guarantee cleanup

~~~python
from contextlib import contextmanager

@contextmanager
def managed_resource():
    print("acquire")
    try:
        yield "resource"
    finally:
        print("release")

with managed_resource() as resource:
    print(resource)
~~~

1. contextmanager adapts a generator function into a context manager.
2. Calling managed_resource creates the manager object.
3. Entering with starts the generator and runs setup until yield.
4. The yielded string becomes the value bound to resource.
5. The body uses the resource.
6. On leaving the block, the generator resumes after yield.
7. finally executes cleanup, even if the with body raised.
8. Any exception from the body is re-raised unless the manager deliberately suppresses it.

Expected output is acquire, resource, release. Use this pattern for scoped setup/cleanup; for a real resource, ensure the cleanup action itself is reliable and does not hide the original exception.
## Study checkpoint

**Key takeaways**
- Context managers pair setup and teardown.
- __exit__ receives exception details and can suppress an exception by returning truthy.
- Context managers are useful beyond files: locks, transactions, and scoped settings.

**Flashcards**
- Q: Which methods implement the context-manager protocol? A: __enter__ and __exit__.
- Q: Is __exit__ called if __enter__ fails? A: No, entry did not complete.
- Q: What does a truthy __exit__ result mean? A: Suppress the exception from the with body.

**Mini quiz**
1. Why keep lock scope short?
2. What belongs before and after yield in a contextmanager generator?
3. Why should suppression of exceptions be rare and deliberate?


## 13. Worked execution trace: exception-aware context cleanup

~~~python
class AuditScope:
    def __enter__(self):
        print("begin")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            print("commit")
        else:
            print("rollback", exc_type.__name__)
        return False


with AuditScope():
    print("work")

try:
    with AuditScope():
        print("work")
        raise ValueError("bad input")
except ValueError:
    print("handled outside")
~~~

**Expected output**

~~~text
begin
work
commit
begin
work
rollback ValueError
handled outside
~~~

**Execution reasoning**
1. Entering the first block calls `__enter__`; the returned object is bound if an `as` target is present.
2. The body completes normally, so `__exit__` receives three `None` values.
3. The manager records the successful path.
4. In the second block, the body raises `ValueError`.
5. Python calls `__exit__` with the exception type, exception instance, and traceback.
6. The manager performs rollback-style cleanup and returns `False`.
7. Because the result is falsey, the original exception continues propagating and is caught by the outer handler.

**Contract warning:** this example illustrates protocol flow; it is not a database transaction implementation. Real database libraries define their own commit/rollback behavior and connection ownership. Follow the library documentation.

**Suppression experiment:** change the final `return False` to `return True`. Predict whether the outer `except` executes. Then explain why silently suppressing an unexpected exception can make application state difficult to diagnose.

**Best practice:** cleanup should not hide the original failure. If cleanup itself can fail, decide how to report both failures and test that behavior explicitly.


## 14. The with statement as a protocol

The context-manager protocol defines a lifetime boundary around a block. It is not restricted to file-like objects. Any object can participate if it implements the required methods.

The conceptual sequence for:

~~~python
with expression as target:
    body()
~~~

is:

1. Evaluate `expression` once to obtain the manager.
2. Find and call its `__enter__()` special method.
3. Bind the returned value to `target`, if an `as` clause exists.
4. Execute the body.
5. Call `__exit__(exc_type, exc_value, traceback)` on normal exit or when an exception leaves the body.

The actual language semantics use special-method lookup on the type, rather than treating the syntax as an ordinary `manager.__enter__()` attribute lookup. This is one reason special methods should be defined on the class.

The object returned by `__enter__` need not be the manager itself. For example, a file object's `__enter__` returns the file object, while a lock's entry typically returns a value useful to the caller depending on the lock API.

**Entry failure:** if evaluating the expression or calling `__enter__` fails, the body does not run and that manager's `__exit__` is not called. Once entry succeeds, exit is arranged for the body, including exceptional exits.

## 15. Exception details and suppression

The three arguments to `__exit__` are:

- `exc_type`: exception class, or `None` on normal exit.
- `exc_value`: exception instance, or `None`.
- `traceback`: traceback object, or `None`.

Returning a truthy value tells Python that the exception from the body has been handled. Returning a falsey value allows it to continue propagating. A manager should not suppress an exception merely because it can.

~~~python
class IgnoreMissingKey:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return exc_type is KeyError


with IgnoreMissingKey():
    {}["missing"]  # KeyError is deliberately suppressed
~~~

This example is narrowly scoped to `KeyError`. A broad `return True` can conceal programming errors, failed invariants, or partially completed work. Suppression is appropriate only when the manager's documented contract truly handles that particular condition.

The manager's `__exit__` is called while an exception is propagating from the body. If `__exit__` itself raises, that new exception propagates; it may replace the original exception as the active failure, with exception context linking the two. Cleanup code should therefore be simple and reliable.

## 16. Multiple context managers and nesting order

Multiple managers can be placed in one `with` statement:

~~~python
with first_manager() as first, second_manager() as second:
    work(first, second)
~~~

This is equivalent in lifetime ordering to nested blocks:

~~~python
with first_manager() as first:
    with second_manager() as second:
        work(first, second)
~~~

Entry occurs from left to right; exit occurs in reverse order. If entering the second manager fails, the first manager has already entered, so its `__exit__` is called during unwinding.

~~~text
enter first
   |
   v
enter second
   |
   v
  body
   |
   v
exit second
   |
   v
exit first
~~~

This reverse-order behavior is a stack discipline: the most recently acquired resource is released first. It is especially important when the second resource depends on the first.

## 17. contextlib tools: suppress, closing, nullcontext

The `contextlib` module provides standard helpers for common patterns:

- `suppress(ExceptionType)` suppresses only the listed exception types.
- `closing(obj)` calls `obj.close()` on exit.
- `nullcontext(value)` provides a no-op context manager, optionally yielding a value.

~~~python
from contextlib import closing, nullcontext, suppress

with suppress(FileNotFoundError):
    remove_optional_file()

with closing(legacy_resource()) as resource:
    resource.read()

manager = open_optional_resource() if should_open else nullcontext(None)
with manager as resource:
    if resource is not None:
        resource.read()
~~~

Use `suppress` only when ignoring the specified exception is part of the intended behavior. `closing` is useful for objects that have `close()` but do not implement the context-manager protocol. Prefer an object's native context manager when it has one, because it may perform more than a simple close.

`nullcontext` is useful when an API accepts an optional resource and you want to avoid duplicating the body. It can also provide a common interface for already-managed and unmanaged values.

## 18. ExitStack: dynamic resource ownership

A normal `with` statement is ideal when the resources are known in the source code. If the number of resources is dynamic, `contextlib.ExitStack` lets code enter them in a loop and still unwind them in reverse order.

~~~python
from contextlib import ExitStack

paths = ["one.txt", "two.txt", "three.txt"]
with ExitStack() as stack:
    streams = [
        stack.enter_context(open(path, encoding="utf-8"))
        for path in paths
    ]
    for stream in streams:
        consume(stream)
~~~

Each successful `enter_context` registers that manager's exit callback. If a later acquisition fails, previously entered managers are still exited. The stack also supports registering cleanup callbacks with `callback()` and `push()`; understand their differences before using them.

Use `ExitStack` for variable-length resource sets, optional acquisitions, and APIs where cleanup actions are discovered during execution. Do not use it merely to avoid a clear nested `with` statement.

## 19. Generator context managers: the exception is thrown at yield

A function decorated with `@contextmanager` must yield exactly once for a successful use. The generator is resumed when the block exits. If the body raises, the exception is thrown back into the generator at the `yield` expression.

~~~python
from contextlib import contextmanager

@contextmanager
def managed():
    acquire()
    try:
        yield resource
    except ExpectedProblem:
        recover_or_record()
        raise
    finally:
        release()
~~~

This explains why `try/finally` around `yield` is essential for cleanup. If you catch an exception and do not re-raise it, the context manager suppresses it. The same suppression rule applies as for a class-based manager: an exception is suppressed only if the generator terminates normally after handling it.

If the generator yields zero times, entering the manager fails. If it yields more than once, exiting the context fails. Keep setup before the yield and teardown in `finally`; use a class-based manager when the protocol needs multiple methods or complex reusable state.

## 20. ContextDecorator and reusable scopes

A context manager can also be used as a function decorator through `contextlib.ContextDecorator` or the `ContextDecorator` behavior provided by `@contextmanager`.

~~~python
from contextlib import contextmanager

@contextmanager
def audit_scope():
    print("begin")
    try:
        yield
    finally:
        print("end")


@audit_scope()
def perform_operation():
    print("operation")
~~~

Calling the decorated function runs it inside the context. This is convenient for applying the same scope to a whole function. A context manager used this way must support the repeated-use semantics required by repeated function calls; a single-use generator instance should not be shared as if it were reusable.

Prefer an explicit `with` block when only part of a function should be inside the scope, or when the lifetime is important enough that hiding it in a decorator would make the code harder to understand.

## 21. Asynchronous context managers

Asynchronous resources may need to wait during setup or teardown. The async context-manager protocol uses `__aenter__` and `__aexit__`, and the block is written with `async with`.

~~~python
class AsyncResource:
    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        await self.disconnect()
        return False


async def use_resource():
    async with AsyncResource() as resource:
        await resource.request()
~~~

Generator-based async context managers use `contextlib.asynccontextmanager` and `async def` with one `yield`:

~~~python
from contextlib import asynccontextmanager

@asynccontextmanager
async def async_resource():
    await connect()
    try:
        yield resource
    finally:
        await disconnect()
~~~

The `async with` statement awaits entry and exit. This allows cleanup to perform asynchronous I/O without blocking the event loop in the same way as synchronous blocking operations would. It does not make CPU-bound work parallel.

For multiple asynchronous resources, use `contextlib.AsyncExitStack`. Cancellation is an important failure path: cleanup should still be attempted, and application code should avoid casually swallowing `asyncio.CancelledError`. Follow the resource library's cancellation and close guarantees.

## 22. Context managers, transactions, and locks

A context manager defines a lifecycle, but the exact meaning of that lifecycle belongs to the API.

**Transactions:** some database APIs commit on successful exit and roll back on exceptional exit; others merely close a cursor or connection. Never assume transaction semantics from the presence of `with`. Read the driver documentation and test both commit and rollback paths.

**Locks:** use the lock's context manager to pair acquire and release. Keep the critical section as short as correctness permits. Avoid calling unknown or blocking code while holding a lock unless the design requires it.

**Temporary state:** context managers can temporarily change decimal precision, environment patches, warning filters, current working directories, or test fixtures, then restore the prior state. Restoration should use `finally` so it happens on errors too.

**Ownership:** a resource manager should make clear whether it owns the resource and will close it, or merely borrows it. Closing a borrowed resource unexpectedly can break callers; failing to close an owned resource can leak it.

## 23. Resource lifetime, failure paths, and performance

A context manager gives deterministic cleanup when control leaves the managed block, including ordinary exceptions. It does not guarantee that cleanup succeeds, that a process survives abrupt termination, or that buffered data has reached durable storage.

Think through these distinct stages:

- **Release:** close a file descriptor, return a connection to a pool, or release a lock.
- **Flush:** move buffered data toward the operating system or underlying stream.
- **Durability:** ensure data is persisted according to the storage system's guarantees.

They are not interchangeable. A successful `with` exit on a file closes the Python stream, but application-level durability may require an explicit flush and an operating-system synchronization strategy appropriate to the use case.

The direct protocol overhead is usually small. More important are how long resources remain held, whether a transaction blocks other work, whether a lock reduces concurrency, and whether cleanup itself performs slow I/O. Scope resources deliberately and profile real workloads when performance is critical.

## 24. Debugging checklist

1. Did the context expression itself raise?
2. Did `__enter__` complete successfully?
3. What exact object did `__enter__` return and bind?
4. Is `__exit__` receiving the expected exception details?
5. Does `__exit__` accidentally return a truthy value?
6. Does cleanup raise and replace or chain the original exception?
7. Are multiple managers entering and exiting in the intended order?
8. Is the resource owned or borrowed?
9. Is a generator manager yielding exactly once?
10. For async managers, are entry and exit awaited and cancellation handled?
11. Does the underlying library promise transaction behavior, or only resource closure?

## 25. Extended labs, interview prompts, flashcards, and challenge

**Labs**
1. Implement a class-based manager that records entry and exit events, including exception details.
2. Write a narrowly scoped suppressing manager and test both the handled and unhandled exception types.
3. Open a dynamic number of files with `ExitStack`; simulate failure halfway through acquisition and verify earlier files close.
4. Adapt an object with only `close()` using `closing`.
5. Use `nullcontext` to unify optional-resource code paths.
6. Write an async generator context manager and consume it inside `asyncio.run`.
7. Test a context manager whose cleanup itself raises; document how the original exception is chained.

**Interview prompts**
- What happens if evaluating the context expression or calling `__enter__` fails?
- What exactly do the arguments to `__exit__` represent?
- How does a truthy return from `__exit__` affect exception propagation?
- What is the entry and exit order for multiple context managers?
- When is `ExitStack` preferable to nested `with` blocks?
- How does an exception from the body reach a generator decorated with `@contextmanager`?
- What is the difference between synchronous and asynchronous context managers?
- Why is a context manager not itself a guarantee of database commit or durable storage?

**Flashcards**
- Q: What is called after successful entry when the body exits? A: `__exit__`.
- Q: Does a truthy `__exit__` result propagate the body exception? A: No, it suppresses that exception.
- Q: In what order do multiple managers exit? A: Reverse order from entry.
- Q: What does `ExitStack` support? A: Dynamic registration and reverse-order cleanup of context managers/callbacks.
- Q: What does `async with` await? A: The asynchronous enter and exit protocol methods.
- Q: Does closing a file guarantee durable storage? A: No; flushing and durability are distinct concerns.

**Mini quiz**
1. Why is `__exit__` not called when `__enter__` raises?
2. If the second manager in a multi-manager `with` fails during entry, which manager exits?
3. What does a generator context manager do with a body exception at its `yield`?
4. When might `closing()` be useful instead of a native `with`?
5. Why is `ExitStack` useful when resource count is only known at runtime?
6. Why must database context-manager semantics be checked in the driver's documentation?

**Challenge — reliable resource bundle:** implement a context manager that opens a configurable collection of resources, records which acquisitions succeeded, releases them in reverse order, and preserves meaningful exception context if cleanup fails. Provide both synchronous and asynchronous variants. Test failure during each acquisition, failure in the body, cleanup failure, cancellation, and successful completion.

**Official references**
- [The with statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement)
- [The contextlib module](https://docs.python.org/3/library/contextlib.html)
- [PEP 343 — The with statement](https://peps.python.org/pep-0343/)
- [Asynchronous context managers](https://docs.python.org/3/reference/compound_stmts.html#the-async-with-statement)
- [AsyncExitStack](https://docs.python.org/3/library/contextlib.html#contextlib.AsyncExitStack)
