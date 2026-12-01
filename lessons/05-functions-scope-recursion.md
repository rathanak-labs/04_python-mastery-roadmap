# Lesson 05 — Functions, Scope, and Recursion

**Practice:** `04_05_functions-scope-recursion`

## 1. Definition
A function is a callable unit of behavior. Parameters receive argument bindings when the function is called. A scope determines where a name can be resolved.

## 2. Why it exists
Functions provide reuse, decomposition, testing boundaries, and abstraction. Scope prevents local implementation details from becoming accidental shared global state.

## 3. Problem
A billing application needs tax calculations in several workflows. A function avoids copy/paste and lets tests target the business rule independently.

## 4. CPython internals
A call creates an execution frame with local bindings, instruction position, and references to relevant code/global/builtin namespaces. CPython's frame and evaluation internals are implementation details.

The LEGB lookup order is: Local, Enclosing, Global, Builtins.

## 5. Syntax and parameters

```python
def format_user(name: str, *, uppercase: bool = False) -> str:
    if uppercase:
        return name.upper()
    return name.title()
```

The `*` makes subsequent parameters keyword-only. `return` exits the call and supplies a result.

## 6. Mutable default trap

```python
def add_item(item, items=[]):
    items.append(item)
    return items
```

The default list is created once when the function is defined, not once per call. Calls can share its state.

Prefer:

```python
def add_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

## 7. Recursion and call stack

```python
def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    if n in (0, 1):
        return 1
    return n * factorial(n - 1)
```

```text
factorial(4)
  -> 4 * factorial(3)
       -> 3 * factorial(2)
            -> 2 * factorial(1)
                 -> 1
```

Each nested call has its own parameter binding. The base case prevents infinite recursion. Python has a recursion limit; recursion is not always the best approach for deep input.

## 8. Common mistakes
- Confusing print with return.
- Mutable default parameters.
- Too many global variables.
- Returning inconsistent types.
- Recursive function without a base case.
- Catching exceptions inside a function without a clear policy.

## 9. Best practices
Prefer small functions with clear names, explicit parameters, one coherent responsibility, and documented side effects. Use keyword-only parameters for options that are easy to misorder. Prefer iterative solutions for unbounded/deep input.

## 10. Complexity
Factorial recursion has O(n) calls and O(n) call-stack space. An iterative factorial can use O(1) additional space. Function-call overhead is real but usually less important than clear design until profiling shows otherwise.

## 11. Exercises
**Beginner:** function for area, temperature conversion, and string normalization.

**Intermediate:** refactor a script into pure calculations and impure I/O; write closure that remembers a prefix.

**Challenge:** implement recursive and iterative directory size calculations; discuss deep trees and error handling.

## Self-check / interview
- Explain LEGB.
- Difference between parameter and argument?
- What happens to local names after return?
- Why are defaults evaluated at definition time?
- How do closures retain access to enclosing bindings?
- When would you avoid recursion?

## Flashcards
- **Frame:** execution context for a function/code block.
- **Closure:** function together with references to variables from enclosing scope.
- **Pure function:** same input yields same output without observable side effects.

## Completion gate
- [ ] Explain a call with a frame diagram.
- [ ] Reproduce and fix mutable-default behavior.
- [ ] Trace recursive calls and base case.
- [ ] Complete `04_05`.

## References
https://docs.python.org/3/tutorial/controlflow.html#defining-functions
https://docs.python.org/3/reference/executionmodel.html
