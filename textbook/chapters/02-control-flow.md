# Chapter 02 — Control Flow

**Level:** Beginner to intermediate · **Prerequisites:** Chapter 01 · **Python:** 3.11+

## Learning outcomes
Choose branching, iteration, and pattern matching appropriately; explain truth testing and short-circuiting; trace loop state; avoid off-by-one errors; and estimate loop complexity.

## 1. Why control flow exists
A program must decide which action applies, repeat work for collections, and stop when a condition is met. Control flow determines which statement executes next:
- **Sequence:** execute statements in order.
- **Selection:** choose a branch with if or match.
- **Iteration:** repeat with for or while.

## 2. Conditions and truth testing
An if statement evaluates an expression and asks Python whether its result is truthy. Truth testing calls __bool__ when defined; otherwise it may use __len__. Zero length is false. An object with neither is true by default.

~~~python
cart = []
if cart:
    print("Ready to checkout")
else:
    print("Cart is empty")
~~~

This is clearer than comparing len(cart) to zero when you only need to know whether the collection contains anything.

### Short-circuit evaluation
and stops when its left operand is falsey; or stops when its left operand is truthy. This can safely guard an attribute access:

~~~python
user = None
if user is not None and user.is_active:
    print("Welcome")
~~~

The second expression is skipped when user is None. Reversing the order could raise AttributeError.

## 3. for-loops use the iterator protocol
A Python for-loop asks an iterable for an iterator, repeatedly requests the next value, binds it to the loop target, and stops when the iterator raises StopIteration.

~~~python
prices = [12.5, 8.0, 4.5]
total = 0.0
for price in prices:
    total += price
print(total)  # 25.0
~~~

Execution trace:
1. prices refers to a list.
2. total is bound to 0.0.
3. for obtains an iterator from prices.
4. Each next value is bound to price.
5. += computes a new sum and rebinds total.
6. Iteration ends when the iterator is exhausted.

A dictionary loop yields keys by default. Use mapping.items() for key/value pairs. Use enumerate(items, start=1) when an index is useful and zip(a, b) for parallel iteration.

## 4. range, while, break, continue, and loop else
range(start, stop, step) represents an integer progression; stop is excluded. A while loop repeats while its condition remains true:

~~~python
attempts = 0
while attempts < 3:
    attempts += 1
    print(f"Attempt {attempts}")
~~~

- break exits the nearest enclosing loop.
- continue skips the remainder of the current iteration.
- A loop's else clause runs when iteration finishes normally, not when break terminates it.

~~~python
numbers = [4, 8, 15, 16]
target = 7
for number in numbers:
    if number == target:
        print("Found")
        break
else:
    print("Not found")
~~~

The else is attached to the for statement, not to an if statement.

## 5. Structural pattern matching
Python 3.10 introduced match/case. It is useful when the structure of a value determines behavior:

~~~python
def describe_command(command):
    match command:
        case ("move", x, y):
            return f"Move to {x}, {y}"
        case ("quit",):
            return "Exit"
        case _:
            return "Unknown command"
~~~

Patterns can destructure sequences, mappings, and class instances. Patterns can bind names and test structure, so match is richer than a traditional switch. Use it when structured alternatives become clearer than nested conditions; not as a replacement for every if statement.

## 6. Memory and execution
~~~text
iterable --iter()--> iterator state
                          |
                        next()
                          |
                    loop target name
                          |
                       loop body
                          |
              next() / StopIteration
~~~

A list iterator normally retains a reference to its list and a current position; it does not copy the entire list. Mutating a collection while iterating can therefore produce surprising results. Prefer iterating over a copy or constructing a new filtered collection.

## 7. Complexity
A single pass over n elements is O(n) time. Two nested passes over n elements are often O(n²), depending on loop bounds and early exits. A list comprehension creating n results uses O(n) additional space. A generator expression can produce values lazily with much smaller additional storage.

## 8. Common bugs
- Off-by-one: range(1, 5) produces 1, 2, 3, 4.
- Infinite while loop: the state that should end the loop never changes.
- Unsafe operand order in short-circuit expressions.
- Mutating a list while iterating.
- Confusing break and continue.
- Assuming loop else means the same thing as if/else.

## 9. Best practices
Use for item in items when no index is needed. Use continue to reduce nesting only when it improves clarity. Keep loop bodies focused. Make while termination conditions obvious. Test first and last iterations. Extract complex loop bodies into well-named functions.

## 10. When to use / when not to use
Use for for iterables and known traversal; while for condition-driven repetition; match for structured alternatives. Do not manually index a list with while when a for loop is clearer. Do not use match to avoid a simple boolean condition.

## 11. Language comparison
- **C:** often loops over indices or pointers; Python for follows the iterator protocol.
- **Java:** enhanced for also abstracts iteration, but Python's protocol is dynamically dispatched.
- **JavaScript:** for...of iterates values; for...in iterates enumerable keys. Python for over dict yields keys.
- **PHP:** foreach is a close analogue; Python also supports arbitrary user-defined iterables.

## 12. Practice lab
1. Implement FizzBuzz for 1 through 100.
2. Find the first duplicate and compare a set-based solution with a nested-loop solution.
3. Implement a retry loop with a maximum of three attempts.
4. Rewrite the loop-else search without loop-else and compare readability.
5. Parse tuple commands with match/case.

**Challenge:** build a menu-driven CLI that validates commands, retries invalid input at most three times, and exits cleanly. Test empty, malformed, and quit inputs.

## Interview check
- How does for use the iterator protocol?
- What is the difference between break and continue?
- When does loop else run?
- Why does short-circuit evaluation matter?
- Compare list comprehensions and generator expressions.

## Further reading
- [Python tutorial: control flow](https://docs.python.org/3/tutorial/controlflow.html)
- [Compound statements reference](https://docs.python.org/3/reference/compound_stmts.html)
- [Iterator types](https://docs.python.org/3/library/stdtypes.html#iterator-types)

## Study checkpoint

**Key takeaways**
- Conditions use truth testing and short-circuit evaluation.
- for loops consume iterators; while loops repeat while a condition is true.
- break, continue, and loop-else have distinct semantics.

**Flashcards**
- Q: What ends a for loop? A: Iterator exhaustion via StopIteration.
- Q: What does continue do? A: Skips to the next iteration.
- Q: When does loop-else run? A: When the loop finishes without break.

**Mini quiz**
1. What values does range(2, 7, 2) produce?
2. Why must a guard appear before a potentially unsafe attribute access?
3. When is match clearer than if/elif?

## 13. Deep worked lab: trace a loop and its state

A loop is easier to debug when you treat each iteration as a small state transition. In this example, we find the first number greater than a threshold and record how many values were examined.

~~~python
values = [3, 7, 2, 9, 5]
threshold = 6
checked = 0

for value in values:
    checked += 1
    if value > threshold:
        matched_value = value
        break
else:
    matched_value = None

print(matched_value)
print(checked)
~~~

### Line-by-line and iteration-by-iteration

1. `values = [...]` creates a list containing five integer references.
2. `threshold = 6` binds a name to the integer used by the comparison.
3. `checked = 0` initializes the counter before iteration.
4. `for value in values:` asks `values` for an iterator. The loop repeatedly requests its next item and binds each item to `value`.
5. `checked += 1` reads the current integer, adds one, and rebinds `checked` to the result. Integers are immutable; this is not an in-place mutation of an integer object.
6. `if value > threshold:` evaluates a comparison. The comparison produces a Boolean result used for truth testing.
7. On values 3 and 2, the condition is false, so execution returns to the loop header for the next item.
8. On value 7, the condition is true. `matched_value = value` binds `matched_value` to 7.
9. `break` exits the nearest enclosing loop immediately. No later list values are requested.
10. Because the loop ended through `break`, its `else` suite is skipped.
11. The two print calls display `7` and `2`.

### State trace

| Iteration | value | checked after increment | value > 6 | Action |
|---:|---:|---:|---|---|
| 1 | 3 | 1 | False | Continue |
| 2 | 7 | 2 | True | Set matched_value, break |

~~~text
values iterator
      |
      +--> 3 --> checked=1 --> condition false
      |
      +--> 7 --> checked=2 --> condition true
                              |
                            break
                              |
                     skip loop-else
                              |
                      print 7 and 2
~~~

### Why the loop else is useful

The `else` suite belongs to the loop statement. It runs when the iterable is exhausted normally, not when `break` exits the loop. If no value matches, `matched_value = None` is assigned by the `else` suite. This avoids a separate flag variable.

### Common debugging mistakes

- If `checked += 1` is moved below the `if`, the matching item is not counted.
- If `break` is replaced with `continue`, later items are still examined and `matched_value` may be overwritten.
- If `matched_value` is not assigned in the loop's `else`, the no-match path can raise `NameError` when it is printed.
- If the loop is changed to `range(len(values))`, the code becomes index-based without needing an index. Prefer direct iteration unless the index is genuinely required.

### Complexity

In the worst case, all n values are examined, so time is O(n). With an early match, the loop stops sooner; best-case work is O(1). The loop uses O(1) additional space because it keeps only a few scalar names and does not build a second collection.

**Challenge:** change the program to return *all* values above the threshold. Explain why removing `break` is not enough unless the result is stored in a collection, and state the resulting time and space complexity.

## 14. Truth testing: the protocol behind if

An `if` statement does not require its condition to already be a Boolean. It asks Python to test the truth value of the object produced by the expression. This lets collections, numbers, and user-defined objects participate naturally in conditions.

The truth-value testing rules are:

1. If an object defines `__bool__()`, Python uses its result. It must be a Boolean.
2. Otherwise, if it defines `__len__()`, zero means false and a nonzero length means true.
3. If neither method is defined, the object is true by default.

~~~python
class ShoppingCart:
    def __init__(self, items: list[str]) -> None:
        self.items = items

    def __len__(self) -> int:
        return len(self.items)


empty_cart = ShoppingCart([])
cart = ShoppingCart(["book"])

print(bool(empty_cart))  # False
print(bool(cart))        # True
~~~

**Line-by-line reasoning**

- `class ShoppingCart` creates a new class object.
- `__init__` stores the supplied list reference on the instance; it does not copy the list.
- `__len__` exposes the number of items through Python's length protocol.
- `bool(empty_cart)` finds no `__bool__`, so it consults `__len__`. The result is zero, therefore false.
- `bool(cart)` obtains length one, therefore true.

If a type defines both methods, `__bool__` takes precedence. A poorly designed `__bool__` can make an object truthy even when its length is zero, so choose semantics deliberately. In particular, do not implement truthiness as a shortcut for a complicated business query or an operation with side effects.

### Short-circuiting is control flow, not just a Boolean formula

The expressions `and` and `or` evaluate left to right and may return an operand rather than a normalized Boolean:

~~~python
def load_profile() -> dict[str, str] | None:
    print("loading")
    return {"name": "Ada"}


profile = None
name = profile and profile["name"]
print(name)  # None; profile["name"] is not evaluated

profile = load_profile()
name = profile and profile["name"]
print(name)  # Ada
~~~

When `profile` is `None`, `and` returns that falsey operand without evaluating the subscription. When the function returns a non-empty dictionary, Python evaluates the right operand and returns its value. This can be concise, but use explicit `if` statements when they make side effects or branching easier to understand.

**Debugging tip:** when an expression raises unexpectedly, split a long condition into named intermediate values. This makes evaluation order visible and helps identify which operand ran.

## 15. Build an iterable and an iterator

An **iterable** is an object from which Python can obtain an iterator. An **iterator** is a stateful object that produces one item at a time and remembers where it is.

The core protocol is:

- `iter(value)` obtains an iterator.
- `next(iterator)` requests the next item.
- When no items remain, `next()` raises `StopIteration`.
- A for-loop handles that exhaustion signal automatically.

~~~python
class Countdown:
    def __init__(self, start: int) -> None:
        self.start = start

    def __iter__(self):
        current = self.start
        while current > 0:
            yield current
            current -= 1


countdown = Countdown(3)
iterator = iter(countdown)

print(next(iterator))  # 3
print(next(iterator))  # 2
print(next(iterator))  # 1
~~~

This class is an iterable: each call to `iter(countdown)` creates a fresh generator iterator with its own local `current` state. The generator function's body starts when the iterator is advanced, not when the generator object is created. Each `yield` returns one value and suspends execution; the next `next()` resumes after that yield.

### Execution picture

~~~text
countdown iterable
      |
      | iter(countdown)
      v
generator iterator A: current = 3
      |
   next()
      v
   yield 3  -- suspended
      |
   next()
      v
   yield 2  -- suspended
      |
   next()
      v
   yield 1  -- suspended
      |
   next()
      v
 function completes -> StopIteration
~~~

Notice the distinction between calling `iter(countdown)` twice and reusing one iterator:

~~~python
first = iter(countdown)
second = iter(countdown)

assert next(first) == 3
assert next(first) == 2
assert next(second) == 3
~~~

The two iterators have independent state because each generator invocation has its own suspended execution state. By contrast, calling `iter()` on an iterator usually returns that same iterator; iterators are consumed as they advance.

### Why not return a list every time?

A list stores all its elements. An iterator can compute or fetch the next value on demand. For a stream of n values, a materialized list usually needs O(n) additional storage; a simple generator can often use O(1) state, excluding the values retained by the caller and any resources held by the generator. Laziness is useful for large files, database cursors, and pipelines, but it also means errors may occur later during iteration and a one-shot iterator cannot be restarted without creating a new one.

## 16. Collection mutation during iteration

A list iterator tracks a position in the list; it does not iterate over an immutable snapshot. Removing an element shifts later elements left, so the iterator may advance past an element that has moved into the current position.

~~~python
numbers = [1, 2, 3, 4, 5]
for number in numbers:
    if number % 2 == 0:
        numbers.remove(number)

print(numbers)
~~~

This code may appear to work for simple inputs, but it is fragile because the collection is being structurally changed while its iterator is active. Prefer building a new collection:

~~~python
numbers = [1, 2, 3, 4, 5]
odd_numbers = [number for number in numbers if number % 2 != 0]
print(odd_numbers)  # [1, 3, 5]
~~~

Or, when in-place mutation is required, iterate over a shallow copy:

~~~python
numbers = [1, 2, 3, 4, 5]
for number in numbers.copy():
    if number % 2 == 0:
        numbers.remove(number)
~~~

The shallow-copy approach is appropriate here because the operation changes the outer list structure, not the objects stored inside it. If nested mutable objects are themselves modified, a shallow copy does not isolate those nested objects.

## 17. Structural pattern matching: patterns, captures, and guards

A `match` statement compares a subject against patterns in order. The first successful case whose guard (if present) is true runs. Patterns are not arbitrary Boolean expressions; they describe structure and can bind names.

~~~python
def handle_message(message: object) -> str:
    match message:
        case {"kind": "greeting", "name": str(name)}:
            return f"Hello, {name}"
        case {"kind": "retry", "attempts": int(attempts)} if attempts < 3:
            return "Retrying"
        case {"kind": "retry", "attempts": int()}:
            return "Retry limit reached"
        case _:
            return "Unsupported message"


print(handle_message({"kind": "greeting", "name": "Ada"}))
print(handle_message({"kind": "retry", "attempts": 2}))
~~~

**Important details**

- The mapping patterns require the named keys but allow additional keys.
- `str(name)` is a class pattern: it checks that the value is a string and binds it to `name`.
- The guard `if attempts < 3` is evaluated only after its pattern succeeds.
- The later retry case catches integer attempt counts not handled by the guarded case.
- `_` is a wildcard pattern and does not bind a name.

A bare name in a pattern is normally a capture pattern, not a comparison against an existing variable. For example, `case expected:` binds the subject to a new name called `expected`; it does not test equality with a variable named `expected`. Use a qualified value pattern such as `case Status.READY:` when you intend to compare against a constant-like attribute.

Sequence patterns also do not treat strings and bytes as ordinary sequences to destructure. This avoids surprising character-by-character matches. Use `match` when the shape of data drives the alternatives; use `if/elif` for ordinary range checks and simple predicates.

## 18. Additional exercises and interview practice

### Exercises

1. Implement a class with `__len__` and demonstrate its truth value for empty and non-empty state.
2. Add `__bool__` to that class. Decide and document whether truth means “contains items” or “is ready for checkout.”
3. Write an iterable that yields squares from 1 through n. Prove that two iterators have independent state.
4. Write a generator that reads a text stream line by line and yields only non-empty normalized lines. Explain what happens if the consumer stops early.
5. Remove all values below a threshold without mutating a list during iteration. Compare a comprehension, a copy-based loop, and a slice assignment.
6. Parse a set of mapping-shaped commands with `match`, including malformed values and extra keys.

### Interview prompts

- What is the difference between an iterable and an iterator?
- Why does a generator retain local state between `yield` operations?
- What does Python do when a for-loop receives `StopIteration`?
- What methods participate in truth-value testing, and which takes precedence?
- Why can removing items from a list while iterating skip values?
- What is the difference between a capture pattern and a value pattern?

### Flashcards

- Q: What does `iter(x)` request? A: An iterator for iterable x.
- Q: What signals normal iterator exhaustion? A: `StopIteration`.
- Q: Does `and` always return True or False? A: No; it returns one of its operands according to short-circuit evaluation.
- Q: Which truth method takes precedence? A: `__bool__`, then `__len__` if `__bool__` is absent.
- Q: Does `case expected:` compare with an existing variable? A: No; it is a capture pattern.
- Q: Does a generator compute all yielded values when created? A: No; its body advances as the iterator is consumed.

### Further reading

- [Truth value testing](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)
- [Iterator types and the iterator protocol](https://docs.python.org/3/library/stdtypes.html#iterator-types)
- [Generator expressions and yield](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [PEP 634 — Structural Pattern Matching: Specification](https://peps.python.org/pep-0634/)
- [PEP 636 — Structural Pattern Matching: Tutorial](https://peps.python.org/pep-0636/)
