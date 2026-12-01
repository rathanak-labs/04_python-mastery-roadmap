# Lesson 04 — Control Flow and Program Logic

**Practice:** `04_04_control-flow-program-logic`

## 1. Definition
Control flow is the order in which statements execute. Conditional statements select a path; loops repeat a block while an iteration rule or condition allows it.

## 2. Why it exists
Programs must react to data and repeat work. Without branching and iteration, the same instruction sequence would need to be duplicated for every possible input or item.

## 3. Problem
A checkout program must reject an empty cart, apply discounts only when eligible, and process every cart line. Conditions express decisions; loops process a collection.

## 4. Internal model
The interpreter evaluates a condition and selects a suite, or repeatedly advances a loop. In CPython, compiled code uses conditional and iteration-related bytecode operations; exact opcode names and layout change across versions.

## 5. Syntax

```python
if total == 0:
    print("Empty cart")
elif total < 0:
    raise ValueError("Total cannot be negative")
else:
    print("Ready to checkout")

for item in items:
    process(item)
```

## 6. Example and line-by-line reasoning

```python
prices = [12.0, 8.5, 4.0]
total = 0.0

for price in prices:
    if price > 0:
        total += price

print(total)
```

- The list binds to `prices`.
- `total` begins at zero.
- `for` requests each item from the iterable.
- The condition tests the current price.
- `+=` updates the running total.
- `print` displays the final accumulator.

Expected output: `24.5`.

## 7. Execution diagram

```text
start
  |
get next price
  |
  v
price > 0?
  | yes       | no
add to total  skip
  \           /
   get next item
       |
  exhausted?
  | no -> repeat
  | yes
  v
print total
```

## 8. Common mistakes
- Off-by-one ranges.
- Infinite loops when state never changes.
- Using a truthy check when an exact condition is required.
- Mutating a collection while iterating over it.
- Deeply nested conditionals that obscure the decision.

## 9. Best practices
Use guard clauses, meaningful boolean names, enumerate/zip when appropriate, and avoid modifying the collection currently being traversed. Make loop termination obvious.

## 10. Performance
A loop over n items is often O(n), but work inside the loop matters. A nested loop can be O(n²). Repeated linear membership checks can turn an apparently simple algorithm into quadratic work; a set may provide more efficient membership for suitable hashable values.

## 11. Exercises
**Beginner:** FizzBuzz, sum numbers, find maximum without max().

**Intermediate:** validate password rules, build a menu loop, count word frequencies.

**Challenge:** given a list of transactions, stop processing after the first invalid transaction but return both valid totals and the error position.

## Self-check / interview
- Difference between for and while?
- What makes a loop terminate?
- What does truthiness mean?
- When is enumerate useful?
- Why is mutating a list during iteration dangerous?

## Flashcards
- **Branch:** one selected control-flow path.
- **Invariant:** condition that remains true through loop execution.
- **Off-by-one:** boundary error caused by incorrect index/count handling.

## Completion gate
- [ ] Write a terminating input-validation loop.
- [ ] Explain the exact number of iterations in a range.
- [ ] Test empty and boundary collections.
- [ ] Complete `04_04`.

## References
https://docs.python.org/3/tutorial/controlflow.html
