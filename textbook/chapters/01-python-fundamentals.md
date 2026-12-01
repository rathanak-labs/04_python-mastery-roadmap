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
