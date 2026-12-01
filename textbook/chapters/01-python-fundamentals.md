# Chapter 01: Python Fundamentals

## Learning outcomes
After this chapter, you should be able to explain the central mechanism, predict runtime behavior, build a tested example, diagnose a common failure, and defend your design choices.

## 1. Definition and mental model
Names bind to objects; expressions produce values; built-in types define behavior. Think of this topic as a set of mechanisms that let a developer express intent while making behavior understandable to both Python and the next person maintaining the code.

## 2. Why it exists and what problem it solves
Programs must represent information, coordinate work, isolate change, and handle failure. Python Fundamentals provides a vocabulary and tools for a recurring class of problems. Use it when it makes the program clearer, safer, or easier to evolve; do not add complexity merely to demonstrate a feature.

## 3. Python internals
CPython compiles source to code objects and evaluates bytecode in frames. Assignment binds a name; it does not copy an object. Reference counting manages most lifetimes and cyclic GC handles unreachable cycles.

Names in namespaces point to objects. Multiple names may reference one mutable list; rebinding one name changes only that binding. Language guarantees are the contract. CPython details can explain behavior and performance, but should not be mistaken for guarantees made by every Python implementation.

## 4. Syntax and worked example
Predict the result before running this example. Then change an input and predict again.

```python
items = [10, 20]
alias = items
alias.append(30)
print(items)          # [10, 20, 30]
print(items is alias) # True
alias = [99]          # rebinding does not change items
```

Trace each statement in order: identify names, objects, function calls, branches, protocol operations, mutations, and returned values. Distinguish changing an object's state from rebinding a name. For production code, add clear names, type hints where useful, and tests.

## 5. Memory / resource visualization
```text
namespace or local frame
    name ───────────────┐
                        ▼
                  Python object
                  state + behavior
```
Names refer to objects; they are not independent boxes containing copied values. For resource-oriented topics, also identify who owns the file, socket, lock, connection, or task and when it is released.

## 6. Execution flow
1. Python evaluates the expression in the active frame.
2. Names are resolved through the applicable namespace and scope rules.
3. The operation, method, protocol, or library function executes.
4. The program receives a value, mutates state, suspends, or raises an exception.
5. Execution continues; object references and external resources follow their lifetime rules.

## 7. Common mistakes and debugging
Confusing `is` with `==`; assuming assignment copies; forgetting `input()` returns `str`; mutable default arguments.
Reproduce the issue with the smallest input. State expected versus actual behavior, inspect boundary values, and add a regression test before changing the implementation.

## 8. Best practices and trade-offs
- Prefer readable, explicit code over clever compression.
- Keep functions and components cohesive with clear responsibilities.
- Validate untrusted input at system boundaries; make failure behavior intentional.
- Follow PEP 8 and use names that communicate meaning.
- Apply DRY when duplication represents the same knowledge; avoid speculative abstractions.
- Know when not to use the feature: choose a simpler construct when it communicates the intent better.

## 9. Performance and complexity
Describe time and space complexity in terms of input size when applicable. Include allocation, I/O, serialization, synchronization, and database round trips when they dominate. Big-O describes growth, not measured wall-clock time. Profile realistic workloads before optimizing; do not invent benchmark results.

## 10. Comparisons with other languages
- **C:** Python automates memory management and dynamic object behavior; C exposes lower-level memory and layout decisions.
- **Java:** Both support object-oriented design, but Python is dynamically typed and uses runtime protocols extensively; Java relies more on compile-time types and explicit interfaces.
- **JavaScript:** Both are dynamic languages with first-class functions, but object models and concurrency/runtime semantics differ.
- **PHP:** Both are used for application development; Python is general-purpose, while PHP has a web-centric language/runtime history.
These are broad comparisons, not claims that one language is universally better.

## 11. Real-world applications
CLI tools, data validation, configuration loading, and scripts.

## 12. Practice lab
1. **Trace:** Write the value and reference/state changes after every statement.
2. **Implement:** Build a small feature using this chapter's central mechanism.
3. **Test:** Cover an ordinary case, an empty case, a boundary case, and an invalid/failure case.
4. **Refactor:** Improve naming and separation of concerns without changing observable behavior.
5. **Explain:** Write a short note describing why your implementation is correct.

## 13. Interview questions
- Explain the mechanism without treating syntax as the entire explanation.
- What does Python do internally when this feature is used?
- Give a common bug and explain how you would reproduce and prevent it.
- Analyze time/space complexity and identify the dominant real-world cost.
- When would you choose an alternative, and what trade-off would you accept?

## 14. Flashcards
- **Core idea:** Python Fundamentals — Names bind to objects; expressions produce values; built-in types define behavior..
- **Runtime:** CPython compiles source to code objects and evaluates bytecode in frames.
- **Engineering rule:** choose the simplest explicit design that preserves correctness and maintainability.

## 15. Self-check quiz
1. Explain the problem this feature solves in two sentences.
2. Predict behavior for empty, boundary, and invalid input.
3. Identify the object/reference or resource lifetime that matters.
4. Name one performance cost and one maintainability trade-off.

## 16. Challenge
Build a small production-shaped component using this topic. Include tests, a README explaining the design, and limitations. Review it against [engineering standards](../../docs/ENGINEERING-STANDARDS.md).

## Further reading
- [Python tutorial](https://docs.python.org/3/tutorial/)
- [Python language reference](https://docs.python.org/3/reference/)
- [Python standard library](https://docs.python.org/3/library/)
- [PEP 8 — Style Guide](https://peps.python.org/pep-0008/)

## Completion evidence
- [ ] I can explain the mechanism without notes.
- [ ] I can trace execution and relevant memory/resource behavior.
- [ ] I completed the lab and challenge.
- [ ] Tests cover normal, boundary, and failure behavior.
- [ ] I can discuss complexity and an alternative.
- [ ] I recorded evidence in [PROGRESS.md](../../PROGRESS.md).
