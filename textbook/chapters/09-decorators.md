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

## 13. Line-by-line worked lab: preserve callable metadata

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


## 14. Worked execution trace: decorator application order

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
