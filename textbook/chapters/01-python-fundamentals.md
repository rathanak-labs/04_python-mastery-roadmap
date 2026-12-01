# Chapter 01 — Python Fundamentals

**Level:** Beginner to intermediate · **Prerequisites:** none · **Python:** 3.11+

## Learning outcomes
Explain values, types, identity, mutability, name binding, expressions, truth testing, and the simplified CPython execution path. Predict aliasing behavior and build a validated small script.

## 1. The mental model: names refer to objects
Python is a high-level, dynamically typed, object-oriented language. A useful mental model is not “a variable is a box containing a value.” Instead:
- **Objects** exist at runtime and have identity, type, and value.
- **Names** are entries in namespaces that refer to objects.
- **Types** determine which operations an object supports.
- **Expressions** perform operations and produce values.
- **Statements** organize those operations into a program.

Assignment binds a name. It does not automatically copy an object. This explains why two names can observe a mutation to one shared list. The [data model](https://docs.python.org/3/reference/datamodel.html#objects-values-and-types) defines object identity, type, and value.

## 2. Built-in types and when to use them

| Type | Example | Mutable? | Typical use |
|---|---|---:|---|
| int | 42 | No | Whole-number quantities |
| float | 3.14 | No | Approximate binary floating point |
| bool | True | No | Conditions |
| str | "hello" | No | Unicode text |
| bytes | b"hi" | No | Binary data |
| list | [1, 2] | Yes | Ordered mutable sequence |
| tuple | (1, 2) | No | Fixed ordered grouping |
| dict | {"id": 7} | Yes | Key/value mapping |
| set | {1, 2} | Yes | Uniqueness and membership |
| None | None | No | Absence of a value |

A name can be rebound to objects of different types. The object has a type; the variable name does not have a permanent declared type.

~~~python
value = 10
print(type(value).__name__)  # int
value = "ten"
print(type(value).__name__)  # str
~~~

The second assignment does not convert the integer. It binds the name to a string.

### Numeric precision
Python float usually uses IEEE 754 binary floating point. Many decimal fractions cannot be represented exactly in base two:

~~~python
print(0.1 + 0.2)  # 0.30000000000000004
~~~

For financial decimal arithmetic, use decimal.Decimal with an explicit rounding policy. For exact counts, use int. For approximate numeric comparisons, consider math.isclose rather than exact equality.

## 3. Worked example: aliasing, copying, and rebinding

~~~python
scores = [70, 80]
alias = scores
snapshot = scores.copy()

alias.append(90)
snapshot.append(100)

print(scores)              # [70, 80, 90]
print(snapshot)            # [70, 80, 100]
print(scores is alias)     # True
print(scores is snapshot)  # False
~~~

**Line-by-line walkthrough**
1. scores = [70, 80] creates a list object and binds scores to it.
2. alias = scores binds a second name to that same object. No copy occurs.
3. snapshot = scores.copy() creates a new outer list containing references to the same elements.
4. alias.append(90) mutates the shared list, so reading scores also shows 90.
5. snapshot.append(100) mutates a different list.
6. is checks object identity. It does not compare contents.

~~~text
scores ─────┐
            ├────> list A [70, 80, 90]
alias ──────┘
snapshot ────────> list B [70, 80, 100]
~~~

A shallow copy duplicates only the outer container. If nested mutable objects exist, they remain shared. Use copy.deepcopy only when recursive copying is genuinely required; it can be expensive and is not suitable for every object.

## 4. Expressions and truth testing
Arithmetic operators include +, -, *, /, //, %, and **. Comparisons include ==, !=, <, <=, >, and >=. Identity uses is; membership uses in. Empty collections, zero, False, and None are falsey. Most other objects are truthy unless their type defines otherwise.

and and or short-circuit and return one of their operands, not necessarily a bool:

~~~python
username = ""
display_name = username or "Guest"
print(display_name)  # Guest
~~~

Use an explicit None identity check when testing the None sentinel: if value is None.

## 5. Input and validation
input() returns str. Convert explicitly and handle invalid input:

~~~python
raw_age = input("Age: ")
try:
    age = int(raw_age)
except ValueError:
    print("Please enter a whole number.")
else:
    if age < 0:
        print("Age cannot be negative.")
    else:
        print(f"Next year: {age + 1}")
~~~

The conversion can fail, so it belongs in the try block. The else block runs only if no exception occurred. In larger programs, keep input/output separate from reusable validation and calculation functions.

## 6. How CPython executes code
The language specification defines Python's observable behavior. CPython is one implementation, not the language itself.

~~~text
source code
    |
 parser / compiler
    |
 code object (bytecode + metadata)
    |
 interpreter evaluation in frames
    |
 objects, values, exceptions
~~~

A function call creates an execution frame with local execution state. CPython primarily uses reference counting to reclaim objects when their reference count reaches zero; cyclic garbage collection supplements it for unreachable reference cycles. Do not write program logic that depends on the exact time an object is destroyed. Inspect bytecode with dis when learning, but bytecode is an implementation detail that can change.

## 7. Common mistakes
- Using is for value equality; use == for ordinary comparisons.
- Assuming assignment copies mutable objects.
- Assuming list.copy recursively copies nested values.
- Forgetting input returns text.
- Expecting exact float arithmetic.
- Using mutable list/dict defaults in function definitions.
- Believing type hints validate values at runtime.

## 8. Best practices and performance
Prefer descriptive names, small functions, explicit conversions, and immutable values when mutation is unnecessary. Use a set for repeated membership checks rather than scanning a long list. List membership is O(n); set membership is average O(1) under ordinary hashing assumptions. A list append is amortized O(1). These are growth models, not wall-clock guarantees.

Use lists for ordered mutable sequences, tuples for fixed groupings, dicts for keyed lookup, and sets for uniqueness/membership. Do not introduce classes for a simple transformation. Do not use float for exact financial arithmetic.

## 9. Language comparison
- **C:** exposes pointers and manual memory concerns; Python names refer to managed objects.
- **Java:** both have identity and garbage collection, but Python is dynamically typed and uses runtime protocols extensively.
- **JavaScript:** both are dynamic, but equality, coercion, numeric, and object rules differ.
- **PHP:** both are dynamic application languages; Python's collection and iteration protocols differ from PHP's array-centric model.

## 10. Practice lab
1. Predict the output above before running it.
2. Shallow-copy a nested list, mutate an inner list, and explain why both views change.
3. Write a function that converts text to a positive integer and handles invalid input.
4. Compare list and set membership with timeit for a realistic repeated-query workload.

**Challenge:** build a command-line unit converter. Validate inputs, separate conversion logic from prompts, test boundaries and invalid values, and explain your type choices.

## Interview check
- Distinguish identity, equality, and mutability.
- Why does b = a not copy a list?
- Explain shallow versus deep copy.
- What does dynamic typing mean?
- Why does CPython use cyclic GC in addition to reference counting?

## Further reading
- [Python tutorial: informal introduction](https://docs.python.org/3/tutorial/introduction.html)
- [Data model: objects, values and types](https://docs.python.org/3/reference/datamodel.html#objects-values-and-types)
- [Execution model](https://docs.python.org/3/reference/executionmodel.html)
- [Garbage collector interface](https://docs.python.org/3/library/gc.html)
- [PEP 8](https://peps.python.org/pep-0008/)
- [dis — bytecode disassembler](https://docs.python.org/3/library/dis.html)
- [tracemalloc — trace Python memory allocations](https://docs.python.org/3/library/tracemalloc.html)
- [sys.getrefcount](https://docs.python.org/3/library/sys.html#sys.getrefcount)

## Study checkpoint

**Key takeaways**
- Names bind to objects; assignment is not a copy operation.
- Mutability, identity, and equality are different concepts.
- CPython internals explain one implementation; the language reference defines portable behavior.

**Flashcards**
- Q: What does is compare? A: Object identity.
- Q: Why can alias.append(x) affect another name? A: Both names may reference the same mutable list.
- Q: What is a shallow copy? A: A new outer container whose nested references may still be shared.

**Mini quiz**
1. Explain why 0.1 + 0.2 may not equal 0.3 exactly.
2. Draw the object-reference diagram for a list and its alias.
3. When should Decimal be preferred to float?

## 11. Deep worked lab: trace names, objects, and mutation line by line

The goal of this lab is to predict what Python will print before running it. The important distinction is between **rebinding a name** and **mutating an object**.

~~~python
def add_bonus(points: list[int], bonus: int) -> list[int]:
    updated = points
    updated.append(bonus)
    return updated


original = [10, 20]
result = add_bonus(original, 5)
original = [0]
print(result)
print(original)
~~~

### Line-by-line execution

1. `def add_bonus(...):` creates a function object and binds the name `add_bonus` to it. The function body is compiled when the module is compiled, but its statements do not run yet.
2. `points: list[int]` and `bonus: int` are parameter annotations. They document expected types; Python does not automatically enforce them at runtime.
3. `updated = points` binds a local name to the exact object passed as the first argument. It does not allocate a new list.
4. `updated.append(bonus)` calls the list method and mutates that list object in place. Any other name referring to the same list observes the mutation.
5. `return updated` returns a reference to that same list object. Returning it does not clone it.
6. `original = [10, 20]` creates a list object and binds the global name `original` to it.
7. `result = add_bonus(original, 5)` evaluates the arguments, creates a function-call frame, binds `points` to the list and `bonus` to integer 5, runs the body, then binds `result` to the returned list.
8. `original = [0]` creates a different list and rebinds the global name `original`. It does not reach backward and change the object already referenced by `result`.
9. `print(result)` displays `[10, 20, 5]`.
10. `print(original)` displays `[0]`.

### Memory picture at the important moments

Immediately after the function returns:

~~~text
global namespace                 heap objects
----------------                 ------------
original ──────────────────────> list A [10, 20, 5]
result   ──────────────────────> list A [10, 20, 5]
~~~

After the later assignment `original = [0]`:

~~~text
global namespace                 heap objects
----------------                 ------------
original ──────────────────────> list B [0]
result   ──────────────────────> list A [10, 20, 5]
~~~

The function's local names belong to its execution frame. When the call returns, that frame is no longer active; the list remains alive because the global name `result` still refers to it. This is a conceptual model of references, not a promise about physical memory addresses.

### What CPython does and what Python guarantees

The language-level behavior is that assignment binds names, function arguments pass object references, and list methods mutate the list. CPython commonly implements local and global namespaces with optimized internal structures and manages object lifetimes primarily with reference counting plus cyclic garbage collection. Other Python implementations may use different memory-management strategies while preserving the language's observable behavior.

### Debugging variations

- Replace `updated = points` with `updated = points.copy()`. Now the append changes a new outer list, not the caller's list.
- Replace `points.append(bonus)` with `points = points + [bonus]`. This creates a new list and rebinds the local parameter name; it does not rebind the caller's name.
- Put a list inside another list and use `.copy()`. The outer list is new, but the nested list reference is shared: this is a shallow copy.

**Checkpoint:** Explain why `result` still refers to the first list after `original` is rebound. If you can draw the two diagrams without looking, you understand the key reference model.

## 12. Name lookup: namespaces, scope, and LEGB

A namespace is a mapping between names and objects. A module has a global namespace; a function call has local execution state; built-ins provide names such as `len` and `print`. Python resolves an unqualified name using the LEGB rule:

1. **Local** — the current function's local scope.
2. **Enclosing** — scopes of enclosing functions, from nearest outward.
3. **Global** — the current module's global namespace.
4. **Built-in** — the built-in namespace.

This rule explains why a name can refer to different objects in different functions. It also explains why assigning to a name inside a function normally makes that name local to the function unless `global` or `nonlocal` changes the binding rule.

~~~python
message = "module"

def make_greeter():
    greeting = "hello"

    def greet(name):
        return f"{greeting}, {name} — {message}"

    return greet


say_hello = make_greeter()
print(say_hello("Ada"))
~~~

**Execution trace**

1. The module binds `message` to the string `"module"`.
2. Executing the `def make_greeter` statement creates a function object and binds its name; the body waits until a call.
3. Calling `make_greeter()` creates a function-call execution context and binds the local name `greeting`.
4. Defining `greet` creates a nested function. Its code refers to `greeting` from the enclosing scope and `message` from the module scope.
5. Returning `greet` lets the nested function outlive the call that created it. The closure retains access to the enclosing binding it needs.
6. Calling `say_hello("Ada")` resolves `greeting` through the enclosing scope and `message` through the global scope.

The output is `hello, Ada — module`. A closure retains access to bindings, not a frozen textual copy of the source variable. The details of closure cells are implementation-oriented; the observable lexical-scope behavior is part of Python's language semantics. Chapter 03 develops functions and closures in more depth.

## 13. CPython inspection lab: bytecode, frames, and memory

Python the language does not require a particular bytecode format, object allocator, or stack/heap layout. The following tools are useful for learning **CPython**, but their output and implementation details can vary by Python version and implementation.

~~~python
import dis

def total_with_tax(price, rate):
    return price * (1 + rate)

print(total_with_tax(100, 0.08))
dis.dis(total_with_tax)
~~~

**What happens**

- When the module is compiled, Python compiles the function body into a code object. When execution reaches the `def` statement, Python creates a function object that refers to that code object and binds the function name.
- The function object refers to that code object and carries function-level metadata such as its globals and defaults.
- Calling the function creates an execution frame with the arguments bound to local names.
- The interpreter evaluates the operations and returns the resulting value.
- `dis.dis()` displays a disassembly of the code object's bytecode. The exact instructions, offsets, and adaptive-specialization details can change between CPython releases; learn the concepts, not a memorized listing.

### Names, frames, and the stack/heap analogy

~~~text
module namespace                 function call frame
----------------                 -------------------
total_with_tax ──> function      price ──> argument object
                                  rate  ──> argument object
                                      |
                                      v
                              evaluation of expressions
                                      |
                                      v
                                  return value

managed object storage (conceptual)
------------------------------------
function object, code object, strings, numbers, lists, ...
~~~

In C, programmers often reason directly about automatic storage, pointers, and heap allocation. In Python, the language-level model is names referring to objects. In CPython, execution frames and an interpreter evaluation stack are involved, and objects are managed by the runtime. Do not assume that a Python local variable is a C-style stack slot or that every implementation uses CPython's exact layout. The diagram is a reasoning aid, not a physical memory map.

### Reference counting and cyclic garbage collection

CPython primarily uses reference counting: when an object's reference count reaches zero, it can usually be reclaimed promptly. Reference counting alone cannot reclaim an unreachable cycle such as two objects that refer to each other. The cyclic garbage collector supplements reference counting for supported container cycles.

~~~python
left = []
right = [left]
left.append(right)

del left
del right
~~~

After the two names are deleted, the two lists can still refer to each other even though the cycle is unreachable from the program's roots. CPython's cyclic collector can detect and reclaim such unreachable cycles. This is an implementation detail: portable Python code should not depend on the exact moment an object is finalized. Use context managers for resources such as files, sockets, and locks because resource lifetime should be explicit.

**Safe inspection guidance**

- Use `dis` to explore bytecode, but do not write application logic that depends on particular opcodes.
- Use `id(obj)` only as an identity/debugging aid during an object's lifetime; it is not a persistent identifier.
- Treat `sys.getrefcount()` as a CPython diagnostic, not an exact count of source-level references. Calling it temporarily creates another reference, and implementation details affect the number.
- Use `tracemalloc` to investigate Python allocation traces and a profiler to investigate performance. Process RSS and Python-managed allocations are different measurements.

## 14. Debugging checklist: predict before running

When two variables appear to change together, ask these questions in order:

1. Are the names bound to the same object? Compare identity with `is` for diagnosis; use `==` when comparing values.
2. Did the code mutate the object, or rebind one name?
3. Is the object mutable? A list can change in place; a string cannot.
4. Is a shallow copy sufficient, or are nested mutable objects still shared?
5. Which namespace supplies the name at this line?
6. Is the claim a Python language guarantee or a CPython implementation detail?

**Additional practice**

- Draw the namespace and object-reference diagram before and after `first = second`, `first.append(...)`, and `first = []`.
- Run the bytecode inspection lab on Python 3.11 and a later CPython release. Compare concepts, not exact instruction names.
- Explain why a context manager is a better resource-lifetime tool than waiting for garbage collection to close a file.

**Additional flashcards**

- Q: What does LEGB describe? A: The order used to resolve an unqualified name.
- Q: What does a closure retain? A: Access to bindings in an enclosing lexical scope.
- Q: Is CPython bytecode a Python language guarantee? A: No; it is implementation- and version-specific.
- Q: Why is reference counting not sufficient for every object graph? A: Unreachable reference cycles can keep one another's counts above zero.
