# Lesson 06 — Collections and Data Structures

**Practice:** `04_06_core-collections-data-structures`

## 1. Definition
A collection stores or organizes multiple values. Python's built-in list, tuple, dict, and set provide different mutation, lookup, ordering, and uniqueness properties.

## 2. Why it exists
Real programs work with groups of things. The choice of data structure determines how naturally an operation can be expressed and how its cost grows with input size.

## 3. Choose by question
- Need ordered mutable sequence? list.
- Need fixed/immutable record-like sequence? tuple.
- Need key-to-value lookup? dict.
- Need uniqueness and membership? set.
- Need text? str, an immutable sequence of Unicode code points.

## 4. Internals
CPython lists are dynamic arrays of object references; dictionaries use hash-table techniques; sets use hash-based membership. These are implementation details and exact internals can change. Hash-based containers require hashable keys/elements.

## 5. Example: word frequency

```python
from collections import Counter

words = ["red", "blue", "red", "green", "blue", "red"]
counts = Counter(words)
print(counts["red"])
```

Expected output: `3`.

`Counter` is a specialized dictionary-like tool for counting hashable values.

## 6. Memory visualization

```text
words -----> list object
                |
                +--> reference to "red"
                +--> reference to "blue"
                +--> reference to "red"

counts ----> mapping object
                "red"   -> 3
                "blue"  -> 2
                "green" -> 1
```

Containers hold references to objects, not necessarily copies of the objects.

## 7. Aliasing and copying

```python
original = [[1], [2]]
shallow = original.copy()
shallow[0].append(99)
print(original)  # [[1, 99], [2]]
```

The outer list is copied, but its inner lists remain shared.

## 8. Common mistakes
- Looking up a missing dict key without handling KeyError/default.
- Using mutable keys/elements in a set/dict.
- Assuming shallow copy duplicates nested structures.
- Repeated list membership for large data when a set is more suitable.
- Depending on undocumented implementation details.

## 9. Best practices
Choose the collection based on operations, not style preference. Use comprehensions for simple transformations, not dense nested logic. Keep dictionaries with consistent key types and stable schemas.

## 10. Performance
Typical expected average dict/set membership is O(1), with worst-case behavior depending on hash collisions and implementation. List indexing is O(1); membership is O(n); inserting at the front is O(n). Always check actual needs and complexity.

## 11. Exercises
**Beginner:** store and display contacts; count scores; remove duplicates preserving order.

**Intermediate:** group orders by customer, sort by date then total, and merge nested records.

**Challenge:** build an LRU cache using a dictionary plus an ordering structure; explain complexity and memory trade-offs.

## Self-check / interview
- List vs tuple?
- Dict vs set?
- Why must dict keys be hashable?
- Shallow vs deep copy?
- Why can a set improve membership checks?
- What does average O(1) mean?

## Flashcards
- **Hashable:** has a hash value that remains stable during its lifetime and supports equality comparison.
- **Aliasing:** multiple names/references share one object.
- **Comprehension:** concise syntax for constructing a collection from an iterable.

## Completion gate
- [ ] Choose containers for three distinct access patterns.
- [ ] Demonstrate nested aliasing and an appropriate copy.
- [ ] Explain complexity of list/dict/set operations.
- [ ] Complete `04_06`.

## References
https://docs.python.org/3/tutorial/datastructures.html
https://docs.python.org/3/library/collections.html
