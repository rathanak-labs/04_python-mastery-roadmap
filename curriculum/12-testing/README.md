# Testing: unittest & pytest

## 1. Definition
Tests are executable specifications checking behavior.

## 2. Why it exists
Fast feedback catches regressions and enables refactoring.

## 3. Problem solved
Fast feedback catches regressions and enables refactoring. Learn when this tool is appropriate and when a simpler alternative is better.

## 4. Python internals
Runner discovers tests; fixtures manage setup/teardown; assertions compare observable behavior.

## 5. Syntax and concepts
Unit/integration tests, assertions, fixtures, parametrization, mocks, coverage.

## 6. Worked example
    def describe(value):
        """Return a readable description."""
        return f"{type(value).__name__}: {value!r}"

    items = [1, 2, 3]
    alias = items
    alias.append(4)
    print(describe(items))
    print(items is alias)

Line by line: def creates a function object; value is a local reference; type(value).__name__ reads the type name; !r uses repr; items binds to a new list; alias binds to that same list; append mutates it; is checks identity. Output: list: [1, 2, 3, 4] and True.

## 7. Memory visualization
    namespace                   conceptual object storage
    items  ------------------\
                               >----> list [1, 2, 3, 4]
    alias  ------------------/
Names are bindings to objects, not boxes containing copied values.

## 8. Execution flow
Test calls code with controlled inputs and compares outputs/state/interactions.
Resolve names in the active namespace; dispatch operations by object type/protocol; produce a value, mutation, or exception. CPython reclaims most objects through reference counting and handles cycles with cyclic GC.

## 9. Common mistakes
Happy-path-only tests, over-mocking, flaky timing, shared mutable fixtures.

## 10. Best practices
Use readable names, explicit behavior, small cohesive units, and tests. Prefer simple designs; follow PEP 8 and validate untrusted input.

## 11. Performance
State time and space complexity where relevant. Big-O describes growth, not every real cost; measure representative workloads.

## 12. Interview questions
1. Test CSV/errors/generators; create fake repository and real DB integration suite.
2. Explain a language guarantee versus a CPython implementation detail.
3. Give a failure mode and describe how to test it.

## 13. Real-world applications
Fast feedback catches regressions and enables refactoring.

## 14. Practice exercises
Test CSV/errors/generators; create fake repository and real DB integration suite.
Add tests for empty, boundary, invalid, and failure inputs. Trace important name bindings and state changes.

## 15. Challenge
Extend the exercise with an alternative implementation and written trade-off analysis.

## Mastery checklist
- [ ] Define the concept and explain why it exists.
- [ ] Predict execution and relevant memory/reference behavior.
- [ ] Implement an example from scratch.
- [ ] Test normal, edge, and failure cases.
- [ ] Explain trade-offs and answer interview questions.
- [ ] Link evidence in [PROGRESS.md](../../PROGRESS.md).

Further reading: https://docs.python.org/3/
