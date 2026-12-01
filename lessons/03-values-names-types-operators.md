# Lesson 03 — Values, Names, Types, and Operators

**Practice:** `04_03_values-names-types-operators`

## Outcomes
Explain Python's object model, name binding, type checks, equality/identity, truthiness, mutation, and basic expression evaluation.

## 1. Definition
In Python, every value is an object. A name is an identifier bound to an object in a namespace. Assignment creates or changes a binding; it does not generally copy the object.

## 2. Why it exists
Separating names from objects supports dynamic binding, shared references, polymorphism, and flexible data structures. The trade-off is that aliasing and mutation can surprise developers who imagine every assignment creates an independent value.

## 3. Problem solved
Consider:

```python
first = [10, 20]
second = first
second.append(30)
print(first)
```

Both names refer to the same list, so the append is visible through either name.

## 4. CPython model
CPython represents objects with runtime structures carrying type information and other metadata. Names in namespaces refer to objects. CPython commonly uses reference counting, supplemented by cyclic garbage collection. These are CPython implementation details, not universal language guarantees.

## 5. Syntax
- `=` binds a name.
- `==` asks whether values compare equal.
- `is` checks object identity.
- `type(x)` returns the object's type.
- `isinstance(x, T)` checks type membership, including subclass relationships.
- `None` is a singleton; use `is None`.

## 6. Example: identity and equality

```python
a = [1, 2]
b = [1, 2]
c = a

print(a == b)  # True: equal contents
print(a is b)  # False: distinct list objects
print(a is c)  # True: same object
```

Memory model:

```text
a -----> [1, 2] <----- c

b -----> [1, 2]   (different list object)
```

## 7. Execution
Each list literal creates a list object; assignment binds a name. Equality dispatches comparison behavior; identity compares whether references designate the same object.

## 8. Common mistakes
- Using `is` to compare strings or integers by value.
- Assuming assignment copies a list/dict.
- Using mutable objects as default parameter values.
- Assuming implementation caching behavior is guaranteed.
- Checking a type with exact equality when subclass acceptance is intended.

## 9. Best practices
Use `==` for value equality, `is None` for the None sentinel, and explicit copying when independent mutable state is required. Prefer duck typing or protocols when behavior matters more than concrete type.

## 10. Performance
A name lookup and object allocation have runtime costs; container operations differ by type. Do not infer performance solely from syntax. Benchmark representative code after selecting the right data structure.

## 11. Exercises
**Beginner:** print type and value of int, float, str, bool, None, list, tuple, dict, and set.

**Intermediate:** predict the output of aliasing, shallow-copy, and nested-list examples.

**Challenge:** create two nested dictionaries, show why a shallow copy still shares nested objects, then implement and test an appropriate deep-copy strategy.

## Self-check / interview
- What is a Python object?
- What does a variable name refer to?
- Difference between equality and identity?
- Why use `is None`?
- What does mutable aliasing mean?
- Why are CPython reference counts not a portable language guarantee?

## Flashcards
- **Binding:** association between a name and an object.
- **Identity:** whether two references designate the same object.
- **Mutability:** whether an object's state can change after creation.

## Completion gate
- [ ] Draw reference diagrams for aliasing.
- [ ] Explain `==` vs `is`.
- [ ] Test shallow vs deep copy.
- [ ] Complete `04_03`.

## References
https://docs.python.org/3/reference/datamodel.html
https://docs.python.org/3/library/copy.html
