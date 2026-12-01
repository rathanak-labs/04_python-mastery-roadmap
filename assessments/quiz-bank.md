# Quiz Bank

Create a quiz per phase. Mix multiple choice, trace-the-code, explain-why, and debugging. Keep answers and reasoning after questions.

1. Why does assigning a list name not copy the list?
2. Difference between is and ==?
3. When is a default argument evaluated?
4. What protocol does a for loop consume?
5. Why does a context manager exit after an exception?
6. Why do type hints not validate runtime input?
7. Compare list, set, and dict operations.
8. When is asyncio a poor fit?
9. What does a transaction protect?
10. What is data leakage in ML?

Write reasoned answers and runnable examples where appropriate.

## Answer key and reasoning

### 1. Why does assigning a list name not copy the list?

Assignment binds a name to an object. For `second = first`, both names refer to the same list; no new list is created. Mutating the list through either name is visible through the other.

```python
first = [1, 2]
second = first
second.append(3)
assert first == [1, 2, 3]
assert first is second
```

### 2. Difference between `is` and `==`?

`is` tests object identity: whether two references point to the same object. `==` tests equality according to the objects' equality implementation. Use `is` for singleton checks such as `value is None`; use `==` for value comparisons.

### 3. When is a default argument evaluated?

A default expression is evaluated once, when the `def` statement executes, not each time the function is called. Therefore a mutable default is shared between calls. Use `None` as a sentinel and create a fresh object inside the function when a new object is needed per call.

```python
def append_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

### 4. What protocol does a `for` loop consume?

A `for` loop obtains an iterator from the iterable (conceptually through `iter()`), repeatedly requests values (through `next()`), and stops when `StopIteration` is raised. The iterable and iterator are distinct concepts; an iterator is itself an iterable and returns itself from `iter()`.

### 5. Why does a context manager exit after an exception?

`with` arranges for the context manager's `__exit__` method to be called when control leaves the suite, including exceptional exit after `__enter__` has succeeded. The exception details are passed to `__exit__`. Returning a truthy value suppresses the exception; returning a falsey value allows it to propagate. If `__enter__` itself fails, `__exit__` is not called.

### 6. Why do type hints not validate runtime input?

Annotations are metadata used by readers, IDEs, and static type checkers. Python does not automatically enforce ordinary function annotations when calls occur. Validate untrusted values at runtime at the system boundary, using explicit checks or a validation library where appropriate.

### 7. Compare list, set, and dict operations.

- A `list` preserves order and allows duplicates; indexed access is O(1), while membership is O(n).
- A `set` stores unique hashable values; membership/add/remove are average O(1), subject to hashing assumptions.
- A `dict` maps unique hashable keys to values; key lookup/insert/delete are average O(1), subject to hashing assumptions. Insertion order is guaranteed by modern Python language semantics.

All three are mutable built-in containers. Their actual performance depends on workload, hashing, resizing, and implementation; complexity is a growth model, not a timing guarantee.

### 8. When is `asyncio` a poor fit?

`asyncio` is usually a poor fit for CPU-bound work that does not yield, synchronous blocking libraries that cannot be adapted safely, or a small sequential task where concurrency adds complexity without benefit. It is most useful for many concurrent I/O operations when the libraries involved support async operation. CPU-bound parallelism may need processes or native code.

### 9. What does a transaction protect?

A database transaction groups operations into a unit with defined commit/rollback behavior and database isolation guarantees. It protects the consistency of related database changes according to the database's constraints and isolation level. It does not automatically include external side effects such as sending an email or charging a remote payment provider.

### 10. What is data leakage in ML?

Data leakage occurs when information unavailable at prediction time influences training or model selection, producing an overly optimistic evaluation. Examples include fitting preprocessing on the full dataset before splitting, using future information as a feature, or repeatedly tuning against the test set. Split data appropriately and fit learned preprocessing only on training data, commonly by using a pipeline.

## How to use this answer key

Treat these as model explanations, not scripts to memorize. For each answer, explain the mechanism in your own words, create a small counterexample or runnable demonstration, and state at least one limitation or trade-off.