# Lesson 01 — Programming and Computational Thinking

**Practice repository:** `04_01_programming-computational-thinking`

## Learning outcomes
You will learn to translate a vague real-world task into inputs, transformations, outputs, and test cases. You will distinguish an algorithm from a program and practice tracing execution before coding.

## 1. Definition
Programming is the process of describing a precise sequence of instructions that a computer can execute. An algorithm is a finite, well-defined method for solving a class of problems. Python is one language for expressing such algorithms.

## 2. Why it exists
Computers execute explicit operations; they do not infer unstated intent. Decomposition reduces a complex task into small pieces that can be reasoned about, tested, and reused.

## 3. Problem solved
Suppose a shop needs to calculate the final price after tax and a discount. A vague instruction like “calculate the total” hides questions: what is the input price, is the discount applied before tax, are negative values allowed, and how should rounding work? Computational thinking makes those assumptions explicit.

## 4. Internal model
At this stage, think of a program as state plus operations. Later, Python names will refer to objects and functions will execute in frames. You do not need bytecode details yet; first become precise about state transitions.

## 5. Pseudocode

```text
INPUT price, discount_rate, tax_rate
VALIDATE all values are within allowed ranges
discounted_price = price * (1 - discount_rate)
tax = discounted_price * tax_rate
total = discounted_price + tax
OUTPUT total
```

## 6. First Python example

```python
def calculate_total(price: float, discount_rate: float, tax_rate: float) -> float:
    discounted_price = price * (1 - discount_rate)
    tax = discounted_price * tax_rate
    return discounted_price + tax


print(calculate_total(100.0, 0.10, 0.08))
```

Expected output:

```text
97.2
```

Line-by-line:
- `def` defines a function named `calculate_total`.
- The three parameters receive the caller's argument objects.
- `:` starts the indented function suite.
- `price * (1 - discount_rate)` computes the discounted amount.
- The second assignment computes tax on the discounted amount.
- `return` sends a result to the caller; it does not print it.
- `print(...)` displays the returned value.

The annotations `: float` and `-> float` document expected types for readers and static tools. Python does not automatically enforce them at runtime.

## 7. Memory visualization

```text
caller
  |
  | calls calculate_total(100.0, 0.10, 0.08)
  v
function call frame
  price         -> 100.0
  discount_rate -> 0.10
  tax_rate      -> 0.08
  discounted_price -> 90.0
  tax              -> 7.2
  return           -> 97.2
```

A function call creates a new local execution context. The exact memory layout is an implementation detail; this diagram is a conceptual model.

## 8. Execution trace
1. Arguments are evaluated.
2. Python binds parameter names in the function's local namespace.
3. It evaluates the first right-hand side and binds `discounted_price`.
4. It computes `tax`.
5. It evaluates the return expression.
6. The function returns; its local names are no longer directly accessible from the caller.
7. `print` formats and writes the returned result to standard output.

## 9. Common mistakes
- Coding before clarifying assumptions.
- Mixing calculation with input prompts and printing.
- Forgetting boundary cases such as zero price or 100% discount.
- Using floating-point values for money in a production financial system without considering decimal arithmetic and rounding policy.
- Writing one large function that is hard to test.

## 10. Best practices
- Write examples and acceptance criteria before implementation.
- Keep calculations separate from user interaction.
- Name quantities with units or clear business meaning.
- Validate at the boundary.
- Make assumptions explicit.

## 11. Performance
This calculation takes constant time and constant extra space: **O(1)** time and **O(1)** space. The important early optimization is correctness and clarity, not micro-optimization.

## 12. Exercises
**Beginner**
1. Convert Celsius to Fahrenheit.
2. Calculate a restaurant bill split between people.
3. Convert seconds to hours, minutes, seconds.

**Intermediate**
1. Write pseudocode for checkout including delivery fee.
2. Identify at least five edge cases for a grade classifier.
3. Separate input parsing from pure calculation.

**Challenge**
Design an algorithm that summarizes daily sales by product. Define the input schema, malformed-record behavior, output, and complexity before coding.

## 13. Self-check and interview
- What is the difference between an algorithm and a program?
- Why decompose a large task?
- What makes an algorithm finite and precise?
- Explain input, state, processing, and output.
- Why separate calculation from printing?

## 14. Flashcards
- **Algorithm:** finite, explicit method for solving a problem.
- **Decomposition:** splitting a complex task into smaller tractable tasks.
- **Acceptance criterion:** observable condition that proves a requirement is met.

## Completion gate
- [ ] Write pseudocode before implementation.
- [ ] Implement at least five small programs.
- [ ] Include input/output examples and boundary tests.
- [ ] Explain one algorithm's steps without reading the code.
- [ ] Complete repository `04_01`.

## References
- Python Tutorial: https://docs.python.org/3/tutorial/
- Think Python (book site): https://greenteapress.com/wp/think-python-3rd-edition/
