# Chapter 09 — Decorators

**Level:** Intermediate · **Prerequisites:** Chapters 01–08 · **Python:** 3.11+

## Learning outcomes
Explain first-class functions and closures, translate decorator syntax into its equivalent assignment, write decorators that preserve metadata, support arbitrary call signatures, and recognize when decorators obscure behavior.

## 1. Why decorators exist
Several functions may need the same additional behavior: timing, logging, authorization, caching, registration, or retries. Copying that behavior into every function causes duplication. A decorator wraps or transforms a callable so the extra behavior is applied consistently.

A decorator is not magic syntax. It is a callable that receives an object (often a function) and returns an object (often a wrapper function).

## 2. Functions are values
Functions can be assigned, passed, and returned:

~~~python
def greet(name):
    return f"Hello, {name}"

say_hello = greet
assert say_hello("Ada") == "Hello, Ada"
~~~

The name say_hello refers to the same function object. This ability allows one function to receive another function as input.

## 3. Build a decorator step by step

~~~python
from functools import wraps

def announce(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@announce
def add(left, right):
    return left + right

assert add(2, 3) == 5
~~~

Line-by-line:
1. wraps is a helper that copies useful metadata from the wrapped callable.
2. announce receives the original function as func.
3. wrapper accepts arbitrary positional and keyword arguments.
4. The wrapper performs extra behavior before the call.
5. func(*args, **kwargs) invokes the original function with the caller's arguments.
6. Returning its result preserves the function's result contract.
7. announce returns wrapper.
8. @announce is equivalent to add = announce(add) after the function definition.

Without functools.wraps, introspection sees the wrapper's name/docstring and tooling may lose metadata. wraps does not make a wrapper's implementation identical to the original; it preserves selected metadata and sets __wrapped__.

## 4. Decorators with configuration
A parameterized decorator adds one more function layer:

~~~python
from functools import wraps

def repeat(times):
    def decorate(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorate

@repeat(3)
def greet():
    print("hello")
~~~

repeat(3) creates a decorator configured with times=3. That decorator receives greet and returns the wrapper. Each invocation of the decorated function calls the original three times. This decorator's return policy is deliberate: only the last result is returned.

## 5. Memory and execution
A wrapper closure retains references to the original function and any configuration captured from an enclosing scope:

~~~text
decorated name
     |
     v
wrapper function object
     | closure cells
     +------> original function
     +------> decorator configuration
~~~

This can keep objects alive longer than expected. Avoid capturing large mutable objects unnecessarily.

## 6. Signature and async concerns
A generic wrapper using *args and **kwargs is flexible, but static tools may not infer the original signature. wraps helps introspection; advanced typing can use ParamSpec to preserve callable parameter types. A decorator around async functions must await the wrapped coroutine or return an awaitable in a way that preserves async semantics. A synchronous wrapper that calls an async function but never awaits it is a common bug.

## 7. Common mistakes
- Forgetting to return wrapper.
- Forgetting to return the wrapped function's result.
- Omitting wraps and losing metadata.
- Accidentally invoking the function during decoration rather than returning a wrapper.
- Changing exceptions or return values unintentionally.
- Decorating async functions with an incompatible synchronous wrapper.
- Stacking decorators without understanding application order.

Decorator order is nested: @outer above @inner is equivalent to function = outer(inner(function)).

## 8. Best practices and when to use
Use decorators for cross-cutting behavior with a clear, consistent contract. Keep them transparent, preserve metadata, document side effects, and test both wrapped and unwrapped behavior. Do not decorate every function just because a framework supports it. If the wrapper makes control flow hard to discover, prefer an explicit helper or composition.

Decorator overhead adds a function call and wrapper logic; measure if the path is performance-critical. Caching decorators also introduce state, memory retention, and invalidation questions.

## 9. Language comparison
- **C:** function pointers can pass behavior, but there is no direct language-level equivalent of Python's decorator syntax.
- **Java:** annotations often provide metadata; proxies/interceptors can add behavior, but the mechanism differs.
- **JavaScript:** higher-order functions can wrap functions in a similar way.
- **PHP:** callable wrappers and attributes can support cross-cutting behavior; Python decorators are direct callable transformations.

## 10. Practice lab
1. Write a decorator that prints a function name before invocation.
2. Add wraps and compare __name__ with and without it.
3. Write a timing decorator using time.perf_counter.
4. Write a configurable retry decorator with a bounded attempt count; do not retry every exception.
5. Write a decorator for an async function and test that it awaits correctly.

**Challenge:** implement a small authorization decorator for a CLI service. Make the policy explicit, test allowed/denied cases, preserve exceptions and return values, and explain why authorization should still be enforced at the actual security boundary.

## Interview check
- What is a decorator?
- Expand @decorator into its equivalent assignment.
- Why use functools.wraps?
- How do parameterized decorators work?
- What changes when decorating an async function?

## Further reading
- [Function definitions and decorators](https://docs.python.org/3/reference/compound_stmts.html#function-definitions)
- [functools.wraps](https://docs.python.org/3/library/functools.html#functools.wraps)
- [PEP 612: ParamSpec](https://peps.python.org/pep-0612/)

## 11. Line-by-line worked lab: preserve callable metadata

~~~python
from functools import wraps

def trace_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        result = func(*args, **kwargs)
        return result
    return wrapper

@trace_call
def multiply(left, right):
    return left * right

assert multiply(3, 4) == 12
~~~

1. Import wraps, which copies useful metadata and records the wrapped callable.
2. trace_call receives the original function object.
3. wrapper accepts the original call's positional and keyword arguments.
4. The print statement adds the cross-cutting trace behavior.
5. func(...) invokes the original function with the same arguments.
6. result stores the returned object; the wrapper then returns it unchanged.
7. trace_call returns wrapper, which becomes the name multiply because of decorator syntax.
8. The assertion checks that decoration did not alter the return contract.

If the wrapper omitted return result, multiply would return None. The wrapper closure retains func, so the original function remains reachable.
## Study checkpoint

**Key takeaways**
- A decorator is a callable transformation, not magic syntax.
- Decorator syntax assigns the result of applying the decorator to the function.
- wraps preserves useful metadata; wrappers must preserve return/exception semantics.

**Flashcards**
- Q: What is @decorator equivalent to? A: function = decorator(function).
- Q: Why use functools.wraps? A: Preserve metadata and set __wrapped__.
- Q: What is a parameterized decorator? A: A function that returns a decorator configured with arguments.

**Mini quiz**
1. Why should a wrapper return the original function's result?
2. What is the order when two decorators are stacked?
3. What must a decorator consider when wrapping an async function?


## 12. Worked execution trace: decorator application order

~~~python
def mark(label):
    print("apply", label)

    def decorate(func):
        print("decorate", label, func.__name__)

        def wrapper():
            print("run", label)
            return func()

        return wrapper

    return decorate


@mark("outer")
@mark("inner")
def task():
    print("task")


task()
~~~

**Expected output**

~~~text
apply outer
apply inner
decorate inner task
decorate outer wrapper
run outer
run inner
task
~~~

**Reasoning:** decorator expressions are evaluated when the function definition executes. The lower decorator is applied first to the original function; the upper decorator then receives the result. At call time, the outer wrapper runs before it delegates to the inner wrapper.

The stacked syntax:

~~~python
@outer
@inner
def task():
    ...
~~~

means:

~~~python
def task():
    ...

task = outer(inner(task))
~~~

**Execution diagram**

~~~text
task name
   |
   v
outer wrapper
   |
   v
inner wrapper
   |
   v
original function
~~~

Each wrapper introduces another call layer and may retain references through closure cells. This is useful for composing logging, authorization, and metrics, but order matters when decorators transform arguments, results, or exceptions.

**Design exercise:** create two decorators, one that converts a result to uppercase and another that adds brackets. Stack them in both orders and predict the different results. Write a test for each order.

**Typing note:** for decorators intended for typed public APIs, use `ParamSpec` and `TypeVar` to preserve the relationship between the wrapped callable's parameters and return type. Metadata copying with `wraps` is helpful, but it does not by itself preserve static type information.


## 13. What Python does when it applies a decorator

A decorator is ordinary function-call and name-binding behavior. Python first evaluates the decorator expression(s), creates the function object, then applies the decorators from the bottom upward. The final returned object is bound to the function's name.

For example:

~~~python
@outer(config)
@inner
def process(item):
    return item
~~~

is conceptually equivalent to:

~~~python
def process(item):
    return item

process = outer(config)(inner(process))
~~~

The decorator expressions are evaluated as part of executing the function definition. This is normally during module import for a top-level definition, but a function defined inside another function is decorated each time that enclosing function executes.

**Important distinction:** the original function object is not modified in place by a typical decorator. The name is rebound to the object returned by the decorator. That object may be a wrapper, a descriptor such as `property`, a callable instance, or something else.

~~~text
before decoration:

process ─────► original function object

after process = decorate(process):

process ─────► wrapper object
                  |
                  +────► original function object
~~~

A wrapper usually retains the original function through a closure cell. A closure is a function object plus references to values from the enclosing lexical scope that the function needs. This is why the wrapped function remains reachable even after the original local name is rebound.

## 14. functools.wraps: metadata, __wrapped__, and introspection

`functools.wraps(original)` is a convenience decorator built on `functools.update_wrapper`. It copies selected metadata such as the name, qualified name, docstring, module, annotations, and type parameters where supported, and sets `__wrapped__` to the wrapped object.

This matters to documentation tools, debuggers, IDEs, and introspection:

~~~python
from functools import wraps
from inspect import signature


def logged(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper


@logged
def create_user(username: str, active: bool = True) -> str:
    """Create a user record."""
    return f"{username}:{active}"


assert create_user.__name__ == "create_user"
assert str(signature(create_user)) == "(username: str, active: bool = True) -> str"
assert create_user.__wrapped__.__name__ == "create_user"
~~~

The displayed signature is obtained by introspection that follows `__wrapped__`; the wrapper's actual Python code still accepts `*args, **kwargs`. Metadata preservation is not a substitute for writing a correct wrapper or correct type annotations.

If a decorator intentionally changes the public call signature, document that transformation and consider whether copying the original signature would mislead users.

## 15. Preserve static typing with ParamSpec

At runtime, `*args` and `**kwargs` allow a generic wrapper to forward calls. For static type checkers, however, a naive annotation such as `Callable[..., object]` loses the relationship between the wrapped function's parameters and return type.

`ParamSpec` captures the parameter types, while `TypeVar` captures the return type:

~~~python
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def preserve_call(func: Callable[P, R]) -> Callable[P, R]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper
~~~

This tells a type checker that the decorated callable accepts the same parameter types and returns the same result type as the original. It does not validate arguments at runtime. Python annotations are metadata for tools and runtime introspection unless a separate validation system enforces them.

Use `ParamSpec` for transparent decorators whose call contract does not change. If the decorator adds, removes, or transforms parameters, model the new contract accurately instead of pretending the signature is unchanged.

## 16. Decorators and descriptors: property, classmethod, and staticmethod

Some built-in decorators return descriptor objects, not ordinary wrapper functions. Their order therefore matters.

~~~python
class Temperature:
    def __init__(self, celsius: float) -> None:
        self._celsius = celsius

    @property
    def fahrenheit(self) -> float:
        return self._celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, value: float) -> "Temperature":
        return cls((value - 32) * 5 / 9)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        return celsius <= 0
~~~

- `property` turns a getter function into a property descriptor.
- `classmethod` turns a function into a descriptor that binds the class as the first argument.
- `staticmethod` turns a function into a descriptor that does not inject an instance or class argument.

For example, `@property` is applied to the function first; the resulting property object is assigned to the class attribute. Stacking a generic function wrapper outside a descriptor can fail because the wrapper may try to call the descriptor object as if it were a normal function.

~~~python
# Correct, familiar order:
@property
def value(self):
    return self._value

# A generic decorator placed outside @property receives a property object:
@some_function_decorator
@property
def value(self):
    return self._value
~~~

The second arrangement only works if `some_function_decorator` explicitly supports property objects. When decorating methods that use descriptors, understand the object each decorator receives. If you write a decorator intended for methods, test it on instance methods, class methods, and static methods separately.

## 17. Class decorators and registration

A class decorator receives the class object after the class body has executed and returns the object that will be bound to the class name. A common use is registration:

~~~python
registry = {}


def register(cls):
    registry[cls.__name__] = cls
    return cls


@register
class JsonExporter:
    def export(self, value):
        return str(value)


assert registry["JsonExporter"] is JsonExporter
~~~

This decorator returns the original class, so class identity and normal construction remain unchanged. A class decorator can also return a replacement class, but doing so affects identity, inheritance, pickling, and introspection. Use replacement carefully and test those interactions.

Registration decorators are often used by plugin systems, serializers, command frameworks, and test discovery. Be aware that registration is a side effect of importing the module: importing a module executes its top-level class definitions and decorators.

## 18. Async-aware decorators

An async function call creates a coroutine object; its body runs when the coroutine is awaited or scheduled. A decorator for async functions must preserve that contract.

~~~python
from functools import wraps


def async_trace(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        print(f"starting {func.__name__}")
        result = await func(*args, **kwargs)
        print(f"finished {func.__name__}")
        return result

    return wrapper
~~~

The key is `await func(...)`. If a normal synchronous wrapper calls an async function and returns its coroutine without awaiting it, it may still be a valid transparent coroutine-producing wrapper in some designs, but it cannot perform logic that depends on the completed result, and careless callers may never await the coroutine. If the wrapper itself is async, it can reliably run before/after behavior around the awaited operation.

Test both successful completion and exceptions. If the wrapped coroutine raises, code after the `await` is skipped unless a `try/finally` or exception handler is used.

Use async-aware wrappers for async tracing, metrics, timeouts, and policy checks. Do not use `asyncio.run()` inside a generic decorator to force a coroutine to run; that conflicts with callers that already have an event loop.

## 19. Stateful decorators, caching, and retry policies

Decorators can close over mutable state. This enables counters, rate limits, caches, and retry policies, but state introduces lifecycle and concurrency questions.

A simple call counter:

~~~python
from functools import wraps


def count_calls(func):
    calls = 0

    @wraps(func)
    def wrapper(*args, **kwargs):
        nonlocal calls
        calls += 1
        result = func(*args, **kwargs)
        return result

    wrapper.call_count = lambda: calls
    return wrapper
~~~

This illustrates closure state, but attaching ad-hoc attributes can be awkward for typing and API design. A callable class can be clearer when the decorator needs substantial state, configuration, reset behavior, or synchronization.

For caching, prefer the standard library's `functools.cache` or `functools.lru_cache` when their keying and invalidation semantics fit. Remember that cached arguments must be hashable, cached results are retained, and mutable return values can be shared between callers. A cache is not automatically correct for functions that depend on time, external state, authorization context, or changing data.

For retries, retry only known transient failures, bound the number of attempts, use backoff, and require idempotent operations or an explicit duplicate-effect strategy. Never blindly retry every exception or a non-idempotent payment/write operation.

## 20. Decorator ordering and behavior contracts

For stacked decorators:

~~~python
@first
@second
def operation():
    ...
~~~

the result is `first(second(operation))`. The outer decorator runs first on each call, but decoration/application itself proceeds from the inner decorator outward.

Order can change semantics. For example, authorization outside caching can ensure each call is authorized before a cached result is returned. Caching outside authorization can accidentally reuse a result without running the authorization check, depending on how the decorators are implemented and keyed.

Write down each decorator's contract:

- Does it change arguments?
- Does it change the return value?
- Does it catch, replace, or suppress exceptions?
- Does it perform I/O or other side effects?
- Does it retain arguments or results?
- Is it safe for concurrent calls?
- Does it support coroutine functions and descriptors?

A decorator should preserve behavior not explicitly documented as changed. Tests should cover the wrapper's behavior and the original callable's return values, exceptions, metadata, and call count.

## 21. Performance and maintainability

Each wrapper adds a layer of Python call dispatch and whatever logic it performs. A stack of many decorators can make tracebacks and debugging more complex, even when `wraps` improves displayed metadata. Caching may speed repeated calls but adds memory use and invalidation complexity. Retry decorators can increase latency and load when a dependency is failing.

Do not assume a decorator is faster or slower enough to matter without measuring the real workload. Use `timeit` for focused microbenchmarks and profilers for end-to-end application behavior. Avoid optimizing away a clear abstraction based on a synthetic benchmark that does not represent production calls.

Prefer explicit composition when:
- the behavior is used at only one call site;
- the wrapper changes control flow substantially;
- the behavior depends on runtime context that is hidden by decoration;
- developers cannot easily discover which policies apply to a function.

## 22. Debugging checklist

When a decorated callable behaves unexpectedly:

1. Expand the decorator syntax into nested function calls.
2. Identify the exact object passed into each decorator.
3. Inspect `callable(obj)`, `type(obj)`, `obj.__name__`, and `obj.__wrapped__` where available.
4. Check whether the wrapper returns the original result.
5. Check whether exceptions are propagated, transformed, or suppressed.
6. Check whether `wraps` is appropriate for the public signature.
7. Check descriptor order for `property`, `classmethod`, and `staticmethod`.
8. For async functions, verify that the coroutine is awaited exactly where intended.
9. Check closure state and cache retention.
10. Test stacked decorators in both the expected call order and failure paths.

## 23. Extended labs, interview prompts, flashcards, and challenge

**Labs**
1. Implement a decorator that records the number of successful calls and exposes a reset operation.
2. Add `ParamSpec` and `TypeVar` annotations to a transparent decorator.
3. Write an async-aware timing decorator and test success and exception paths.
4. Build a class-registration decorator and test module import behavior.
5. Implement a bounded retry decorator for one explicitly chosen transient exception; include exponential backoff and a test proving permanent exceptions are not retried.
6. Compare `@property` and a custom decorator's order using a small class.

**Interview prompts**
- When is a decorator expression evaluated?
- What object is assigned to a decorated function's name?
- What does `functools.wraps` copy and what does it not do?
- How does `ParamSpec` preserve a wrapped callable's parameter types?
- Why does decorator order matter with descriptors?
- What changes when the decorated callable is asynchronous?
- What are the risks of stateful decorators and caches?
- Why must retries be bounded and restricted to transient failures?

**Flashcards**
- Q: What is the conceptual expansion of stacked decorators? A: `name = outer(inner(name))`.
- Q: What does `__wrapped__` provide? A: A reference to the wrapped object for introspection and tooling.
- Q: Does `wraps` preserve static types by itself? A: No; use appropriate type annotations such as ParamSpec.
- Q: What does `classmethod` bind? A: The class as the first argument.
- Q: Why must an async wrapper await the original coroutine? A: To run logic around its completed result and preserve async execution semantics.
- Q: What is a retry decorator's key safety constraint? A: Retry only bounded transient failures, with idempotency considered.

**Mini quiz**
1. At what point does a top-level decorator run relative to a later function call?
2. Why is a wrapper's `__name__` not necessarily the original function's name?
3. What type information does ParamSpec preserve?
4. Why can putting a generic wrapper outside `@property` fail?
5. Why might caching a function that returns a mutable list be surprising?
6. Why is retrying a payment operation unsafe without idempotency protection?

**Challenge — production-ready policy decorators:** implement a small set of composable decorators for structured logging, authorization, and bounded retry. Preserve metadata and static call signatures where possible. Define the order explicitly, make async support intentional, and write tests for success, denial, transient failure, permanent failure, cancellation, and exception propagation. Explain which security checks must still be enforced by the service or data boundary rather than trusting a Python wrapper alone.

**Official references**
- [Function definitions and decorator application](https://docs.python.org/3/reference/compound_stmts.html#function-definitions)
- [functools.wraps and update_wrapper](https://docs.python.org/3/library/functools.html#functools.wraps)
- [ParamSpec and callable typing](https://docs.python.org/3/library/typing.html#typing.ParamSpec)
- [Descriptor how-to guide](https://docs.python.org/3/howto/descriptor.html)
- [PEP 612 — Parameter Specification Variables](https://peps.python.org/pep-0612/)
