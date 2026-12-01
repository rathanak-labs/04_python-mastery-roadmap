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


## 14. Argument binding: how a call fills parameters

A function definition creates a callable interface; a function call supplies values to that interface. **Argument binding** matches each supplied argument to a parameter name. Python performs this matching before the function body begins. If the call cannot be matched unambiguously, Python raises TypeError and the body does not run.

~~~python
def describe(name, /, greeting="Hello", *, punctuation="!"):
    return f"{greeting}, {name}{punctuation}"

describe("Mina")                                  # "Hello, Mina!"
describe("Mina", "Welcome", punctuation=".")      # "Welcome, Mina."
describe(name="Mina")                             # TypeError
describe("Mina", "Welcome", "!!!")                # TypeError
~~~

Read the signature from left to right:
- name is positional-only because it appears before /.
- greeting is positional-or-keyword.
- punctuation is keyword-only because it appears after *.

The slash and bare star are syntax markers; they are not values passed to the function. A positional-only name cannot be supplied by keyword. A keyword-only parameter must be supplied by name unless it has a default.

**Binding sequence**
1. Python evaluates the call's argument expressions.
2. Positional values are assigned to eligible parameters from left to right.
3. Keyword values are matched by parameter name.
4. Defaults fill parameters that remain unassigned and have defaults.
5. Extra positional values are collected by *args, and extra keyword values by **kwargs, when those collectors exist.
6. If a required parameter is missing, a parameter receives multiple values, or an unexpected argument remains, Python raises TypeError.
7. Only after successful binding does the function body execute.

Make required identity-defining values positional when that reads naturally, and make optional configuration keyword-only when callers benefit from explicit names.

## 15. Variadic arguments and argument unpacking

In a function definition, *args collects additional positional arguments into a tuple. **kwargs collects additional keyword arguments into a dictionary. The names args and kwargs are conventions; the asterisks define the behavior.

~~~python
def audit_event(event_name, *details, actor="system", **metadata):
    return {
        "event": event_name,
        "details": details,
        "actor": actor,
        "metadata": metadata,
    }

record = audit_event(
    "file_uploaded",
    "report.pdf",
    2048,
    actor="mira",
    request_id="req-42",
)
assert record == {
    "event": "file_uploaded",
    "details": ("report.pdf", 2048),
    "actor": "mira",
    "metadata": {"request_id": "req-42"},
}
~~~

The extra positional values become the details tuple. The named actor parameter consumes its keyword. Remaining keyword arguments are collected in metadata.

The reverse operation is **unpacking** at the call site:

~~~python
def create_user(username, active=True, *, role="reader"):
    return username, active, role

positional = ("sora", False)
options = {"role": "editor"}
assert create_user(*positional, **options) == ("sora", False, "editor")
~~~

Here *positional expands an iterable into positional arguments, while **options expands a mapping into keyword arguments. The mapping's keys must be valid parameter names for the target call. Duplicate values—for example, a name supplied both positionally and through **options—raise TypeError.

Use variadic parameters for genuine extension points such as wrappers, logging adapters, and forwarding functions. Do not use **kwargs to hide a poorly designed interface or silently accept misspelled options.

## 16. Defaults are stored on the function object

Default expressions are evaluated when the def statement executes, not each time the function is called. The resulting objects are stored on the function object and reused by calls that omit those arguments.

~~~python
def make_label(prefix, suffix="!"):
    return f"{prefix}{suffix}"

assert make_label.__defaults__ == ("!",)
assert make_label("Ready") == "Ready!"
~~~

For positional parameters, __defaults__ contains the trailing positional defaults as a tuple. Keyword-only defaults are exposed through __kwdefaults__, a dictionary (or None when there are none).

This explains the mutable-default trap: if the stored default is a list, dictionary, or set, every call that omits that parameter receives a reference to the same object. The None sentinel pattern works because the function creates a new mutable object inside each call.

**A subtle distinction:** the default object is shared, but a caller-supplied argument replaces the default for that invocation. A safe API must also decide whether it may mutate a caller-supplied object.

~~~python
def append_item(item, items=None):
    if items is None:
        items = []
    result = items.copy()
    result.append(item)
    return result

original = ["existing"]
updated = append_item("new", original)
assert original == ["existing"]
assert updated == ["existing", "new"]
~~~

This version promises not to mutate the caller's list. The shallow copy is sufficient for appending a reference; it does not recursively copy nested objects.

## 17. Closures, late binding, and independent state

A closure is a function together with access to bindings from enclosing scopes. A closure can keep an enclosing binding reachable after the outer function call has returned.

A common surprise is **late binding**: a closure normally looks up the current value of the captured name when the inner function is called, not when the inner function is created.

~~~python
def make_multipliers():
    return [lambda value: factor * value for factor in range(3)]

multipliers = make_multipliers()
assert [function(10) for function in multipliers] == [20, 20, 20]
~~~

All three functions refer to the same enclosing factor binding. After the loop finishes, that binding contains 2, so each function multiplies by 2.

One common fix is to bind the current value as a default argument:

~~~python
def make_multipliers():
    return [
        lambda value, factor=factor: factor * value
        for factor in range(3)
    ]

multipliers = make_multipliers()
assert [function(10) for function in multipliers] == [0, 10, 20]
~~~

The default expression is evaluated as each lambda is created, so each function stores its own current factor in its defaults. For more complex behavior, prefer a named factory function or a small class; those make captured state more explicit.

**Memory model**

~~~text
multipliers
   |
   +--> function 0: default factor = 0
   +--> function 1: default factor = 1
   +--> function 2: default factor = 2

late-binding version:
function 0 ----+
function 1 ----+----> one shared enclosing cell: factor = 2
function 2 ----+
~~~

Use closures for compact behavior with a small amount of private state. Use a class when state has several fields, multiple operations, validation rules, or a lifecycle that deserves a named abstraction.

## 18. Function objects, frames, and annotations

A function object and a function call frame are different things:

- The **function object** is the reusable callable created by def or lambda. It holds references to its code and relevant execution environment, along with metadata such as defaults and annotations.
- A **frame** represents one active execution of that code. Each call has its own local bindings and instruction position. Recursive calls therefore have separate active frames even though they invoke the same function object.

Conceptual picture:

~~~text
module name ──> function object
                    |
                    +──> code object
                    +──> globals namespace
                    +──> defaults / annotations
                    |
              call function(...)
                    |
                    v
               call frame
               local names
               current execution
                    |
                 return
                    v
              caller resumes
~~~

In CPython, frames and evaluation details are implementation mechanisms. Other Python implementations may organize execution differently while preserving Python's language-level behavior.

Annotations are metadata attached to a function; Python does not automatically enforce them as runtime type checks.

~~~python
def repeat_text(text: str, count: int) -> str:
    return text * count

assert repeat_text.__annotations__ == {
    "text": str,
    "count": int,
    "return": str,
}
~~~

Annotations can support IDEs, static type checkers, documentation tools, and frameworks. If an application needs runtime validation, implement it explicitly or use a validation library. Do not assume an annotation prevents a caller from passing an incompatible value.

## 19. Recursion: calls, base cases, and resource limits

A recursive function solves a problem by calling itself on a smaller subproblem. A correct recursive design needs:
1. A **base case** that can be answered without another recursive call.
2. A **progress step** that moves each call toward a base case.
3. A combination step that builds the answer from the smaller result.

~~~python
def factorial(number):
    if number < 0:
        raise ValueError("number must be non-negative")
    if number < 2:
        return 1
    return number * factorial(number - 1)

assert factorial(0) == 1
assert factorial(5) == 120
~~~

For factorial(4), calls descend before returning:

~~~text
factorial(4)
  4 * factorial(3)
        3 * factorial(2)
              2 * factorial(1)
                    1  <- base case
              2 * 1 = 2
        3 * 2 = 6
  4 * 6 = 24
~~~

Each active call needs its own execution state. For this implementation, time complexity is O(n) and call-stack space is O(n), because there are n-sized nested calls before unwinding. Python does not guarantee tail-call elimination; do not rely on tail recursion to avoid stack growth. For deep or unbounded input, an iterative loop or an explicit stack is usually safer.

**Debugging recursion:** inspect the base case first, then verify that every recursive call makes measurable progress. A missing base case or a step that does not approach it can lead to RecursionError.

## 20. Additional practice, review, and references

**Practice**
1. Write a function with one positional-only parameter, one positional-or-keyword parameter, and two keyword-only parameters. Test valid and invalid calls.
2. Write a wrapper that forwards *args and **kwargs to another function without changing their meaning.
3. Inspect __defaults__ and __kwdefaults__ for a function with both kinds of defaults.
4. Reproduce the late-binding multiplier behavior, explain why it happens, and fix it with a factory function.
5. Write a closure-backed running average, then implement the same abstraction as a class.
6. Implement factorial iteratively and compare its call-stack space with the recursive version.

**Interview prompts**
- What happens between evaluating a call and entering the function body?
- Why do mutable defaults persist across calls?
- Explain the difference between *args in a definition and *values in a call.
- What does late binding mean in a closure?
- How does a function object differ from a frame?
- Why do annotations not guarantee runtime types?
- When is recursion a poor choice in Python?

**Flashcards**
- Q: When are default expressions evaluated? A: When the def statement executes.
- Q: What type is args inside a def f(*args) function? A: A tuple.
- Q: What type is kwargs inside a def f(**kwargs) function? A: A dictionary.
- Q: What does / mark in a signature? A: The preceding parameters are positional-only.
- Q: What does a bare * mark? A: Parameters after it are keyword-only.
- Q: Why can closures outlive outer calls? A: Their captured bindings remain reachable through the closure.
- Q: Are annotations runtime validation? A: No; they are metadata unless a separate tool interprets them.

**Mini quiz**
1. Predict the output of two calls to a function whose default is a list that it appends to.
2. Why does a function with def f(value, /) reject f(value=3)?
3. What is the difference between f(*items) and defining def f(*items)?
4. Why do three lambdas created in one loop sometimes use the same final loop value?
5. What are the time and call-stack space complexities of the recursive factorial above?

**Challenge — callback pipeline:** implement a function that accepts an iterable of values and a sequence of transformation callables. Apply each transformation to each value, keep the original input unchanged, validate that every pipeline stage is callable, and write tests for empty input, invalid stages, and a transformation that raises an exception. Explain the time and space complexity in terms of the number of values and stages.

**Official references**
- [More on defining functions — Python Tutorial](https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions)
- [Function definitions — Python Language Reference](https://docs.python.org/3/reference/compound_stmts.html#function-definitions)
- [Calls — Python Language Reference](https://docs.python.org/3/reference/expressions.html#calls)
- [Execution model and name resolution](https://docs.python.org/3/reference/executionmodel.html)
- [Function object data model](https://docs.python.org/3/reference/datamodel.html#user-defined-functions)
- [Typing documentation](https://docs.python.org/3/library/typing.html)
- [Recursion limit — sys](https://docs.python.org/3/library/sys.html#sys.getrecursionlimit)
