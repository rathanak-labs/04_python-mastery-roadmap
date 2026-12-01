# Chapter 03 — Functions

**Level:** Beginner to intermediate · **Prerequisites:** Chapters 01–02 · **Python:** 3.11+

## Learning outcomes
Explain why functions are objects; distinguish parameters and arguments; design readable call signatures; reason about local scope and closures; avoid mutable-default bugs; and test functions independently.

## 1. Definition and purpose
A function is a callable unit of behavior with a defined interface. It enables reuse, abstraction, decomposition, and independent testing. A good function has one coherent purpose, explicit inputs, and an intentional result or side effect.

## 2. Define and call a function

~~~python
def calculate_discount(price: float, rate: float = 0.10) -> float:
    """Return the price after applying a discount rate."""
    if price < 0 or not 0 <= rate <= 1:
        raise ValueError("price and rate are outside the valid range")
    return price * (1 - rate)

final_price = calculate_discount(100.0, rate=0.20)
print(final_price)  # 80.0
~~~

Line-by-line:
1. def begins a function definition. Executing it creates a function object and binds calculate_discount to it.
2. price and rate are parameters: names that receive argument values when called.
3. The annotations describe expected types; Python does not enforce them automatically.
4. rate=0.10 is a default expression evaluated once when the def statement executes.
5. The docstring is available through the function's __doc__ attribute.
6. The if statement checks preconditions.
7. raise ValueError signals invalid input instead of returning a misleading value.
8. return sends a result to the caller and ends this invocation.
9. The call uses a keyword argument, making the meaning of 0.20 explicit.

## 3. Parameter kinds and API design
Python supports positional-only parameters (before /), positional-or-keyword parameters, keyword-only parameters (after *), arbitrary positional arguments (*args), and arbitrary keyword arguments (**kwargs).

~~~python
def connect(host, port=5432, /, *, timeout=5.0, ssl=True):
    return {
        "host": host,
        "port": port,
        "timeout": timeout,
        "ssl": ssl,
    }

settings = connect("db.example", 5432, timeout=2.0)
~~~

Positional-only parameters can preserve freedom to rename internal parameter names. Keyword-only parameters make optional configuration self-documenting. Use these features when they clarify a public API, not merely because they exist.

## 4. The mutable default argument trap
Default expressions are evaluated once when the function is defined. A mutable default is therefore shared across calls:

~~~python
def add_tag(tag, tags=[]):  # BUG: one list is reused
    tags.append(tag)
    return tags
~~~

Use None as a sentinel:

~~~python
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags

print(add_tag("python"))   # ['python']
print(add_tag("backend"))  # ['backend']
~~~

The new list is created for each call that omits tags. If a caller supplies a list, this implementation mutates that list; decide whether that is part of the contract. If not, copy or return a new list.

## 5. Scope, namespaces, and LEGB
Name lookup in a function follows:
- **Local:** current function's local namespace.
- **Enclosing:** enclosing function scopes.
- **Global:** module namespace.
- **Built-in:** built-in namespace.

~~~python
def make_tax_calculator():
    local_rate = 0.10
    def calculate(amount):
        return amount * (1 + local_rate)
    return calculate

tax = make_tax_calculator()
print(tax(100))  # 110.0
~~~

The inner function closes over local_rate. A closure retains access to the enclosing binding after the outer function returns. nonlocal allows rebinding an enclosing function variable; global declares assignment to the module namespace. Avoid global mutable state in normal application design.

## 6. Internal execution and memory
A function object refers to its code object, globals, defaults, annotations, and other metadata. Calling it creates an execution frame with local bindings and state. Returning unwinds that frame. Objects referenced by a closure can remain alive after the outer call finishes.

~~~text
outer function frame
  local_rate
      |
  closure cell
      |
  inner function object
      |
  retained after outer function returns
~~~

Recursion creates nested calls/frames. Python does not generally perform tail-call elimination, so deep recursion can hit the recursion limit. Prefer iteration or an explicit stack for deep traversals.

## 7. Functions are first-class objects
Functions can be assigned to variables, stored in containers, passed as arguments, and returned:

~~~python
def apply_twice(operation, value):
    return operation(operation(value))

def increment(number):
    return number + 1

assert apply_twice(increment, 3) == 5
~~~

This supports callbacks, decorators, event handlers, strategy objects, and dependency injection.

## 8. Common mistakes
- Forgetting return: the function returns None.
- Mutating caller-owned data without documenting it.
- Using mutable defaults.
- Shadowing built-ins such as list, str, or sum.
- Combining parsing, business logic, persistence, and printing in one function.
- Assuming annotations validate runtime values.

## 9. Best practices and complexity
Use descriptive verb-based names, short docstrings for public behavior, and useful type hints. Prefer keyword arguments for optional settings. Keep I/O at the edges and core calculations deterministic where possible. Complexity depends on the body: one pass over n items is O(n); building n outputs takes O(n) extra space.

Use a function when behavior deserves a name, reuse, or independent test. Avoid functions so tiny or numerous that they obscure the actual flow. Consider a configuration object when many parameters form one cohesive concept.

## 10. Language comparison
- **C:** function pointers allow callbacks, but Python functions are ordinary objects.
- **Java:** lambdas and functional interfaces support callbacks; Python has direct callable objects and closures.
- **JavaScript:** both have closures and first-class functions, but scope/hoisting details differ.
- **PHP:** both support closures and callable values; parameter-kind syntax differs.

## 11. Practice lab
1. Write a pure function that calculates sales tax.
2. Add validation and test negative, zero, and boundary rates.
3. Write a function with positional-only and keyword-only parameters.
4. Reproduce and fix the mutable-default bug.
5. Build a closure that creates independent counters.

**Challenge:** create a pricing module with separate subtotal, discount, tax, and final-total functions. Add annotations, docstrings, tests, and a note about mutation.

## Interview check
- Parameter versus argument?
- When are defaults evaluated?
- Explain LEGB and closure cells.
- What happens without return?
- What does first-class function mean?

## Further reading
- [Defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [Function parameters](https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions)
- [Execution model](https://docs.python.org/3/reference/executionmodel.html)

## Study checkpoint

**Key takeaways**
- A def statement creates a function object; calling it creates an execution frame.
- Default argument expressions are evaluated once at function definition.
- Closures retain access to enclosing bindings.

**Flashcards**
- Q: Parameter versus argument? A: Parameter is the function's local input name; argument is the value supplied by the caller.
- Q: What is LEGB? A: Local, Enclosing, Global, Built-in lookup.
- Q: Why use None as a mutable-default sentinel? A: To create a fresh mutable object per call.

**Mini quiz**
1. What does a function return if execution reaches the end without return?
2. Explain how a closure can outlive its outer function call.
3. When should a parameter be keyword-only?


## 12. Worked execution trace: a closure-backed counter

~~~python
def make_counter(start: int = 0):
    count = start

    def increment(step: int = 1) -> int:
        nonlocal count
        count += step
        return count

    return increment


counter = make_counter(10)
print(counter())       # 11
print(counter(5))      # 16
~~~ 

**Why this works:** calling `make_counter(10)` creates a local binding named `count` and then creates the nested function. The nested function refers to that enclosing binding. Returning the nested function does not discard the binding because the returned function keeps a closure cell that provides access to it.

**Line-by-line execution**
1. `make_counter(10)` binds the argument value `10` to parameter `start`.
2. `count = start` binds the local name `count` to the integer object `10`.
3. Executing the nested `def` creates the `increment` function object. Its code refers to the enclosing `count` name.
4. `return increment` returns the function object. The outer call frame finishes, but the captured binding remains reachable through the closure.
5. `counter()` uses the default step `1`; `nonlocal count` tells Python that assignment targets the enclosing binding.
6. `count += step` computes a new integer and rebinds the closure cell to it. Integers are immutable; this is rebinding, not in-place mutation.
7. `counter(5)` repeats the process with a step of five.

**Reference picture**

~~~text
counter ───────────────► function object: increment
                              |
                              ▼
                         closure cell
                              |
                              ▼
                         integer 16

make_counter frame: finished
captured count binding: still reachable
~~~

Two calls to `make_counter` create independent closure cells. This is useful for small stateful callables, but a class is often clearer when the state becomes complex or needs several named operations.

**Complexity:** each increment performs a constant number of operations, so it is O(1) time and O(1) retained state per counter.

**Variations to investigate**
- Create two counters and prove that updating one does not change the other.
- Add a `reset()` operation by returning a small object or using a class.
- Remove `nonlocal` and predict the result. Python will treat an assigned local name as local unless declared otherwise.

**Common trap:** `nonlocal` does not mean global. It targets the nearest enclosing function scope that already binds the name.

## 13. Interview and design extension
A useful function contract answers four questions: What inputs are accepted? What result is returned? What state may be changed? Which failures may be raised? Document these explicitly for public APIs.

For a deterministic function, the same inputs should produce the same result without observable side effects. Pure functions are easier to test and compose. Functions that perform I/O are still valid, but keep those effects visible at the boundary.

**Challenge extension:** write a closure-based running average. Track the total and count in enclosing bindings, return the current average after each observation, and test empty-state behavior. Then implement the same abstraction as a class and compare readability.
