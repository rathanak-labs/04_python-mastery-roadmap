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

## 13. Line-by-line worked lab: guarantee cleanup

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


## 14. Worked execution trace: exception-aware context cleanup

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
