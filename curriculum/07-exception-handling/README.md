# Exception Handling

## 1. Definition
Exceptions represent abnormal control flow and communicate failure.

## 2. Why it exists
Reliable programs distinguish invalid input from defects and clean up resources.

## 3. Problem solved
Reliable programs distinguish invalid input from defects and clean up resources. Learn when this tool is appropriate and when a simpler alternative is better.

## 4. Python internals
Raised exception propagates through frames until a matching handler; finally runs during unwinding.

## 5. Syntax and concepts
try/except/else/finally, raise, custom errors, chaining, assert.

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
Search outward for handler; run finally blocks while frames unwind.
Resolve names in the active namespace; dispatch operations by object type/protocol; produce a value, mutation, or exception. CPython reclaims most objects through reference counting and handles cycles with cyclic GC.

## 9. Common mistakes
Swallowing errors, bare except, broad catches, exception-driven normal branching.

## 10. Best practices
Use readable names, explicit behavior, small cohesive units, and tests. Prefer simple designs; follow PEP 8 and validate untrusted input.

## 11. Performance
State time and space complexity where relevant. Big-O describes growth, not every real cost; measure representative workloads.

## 12. Interview questions
1. Add domain validation errors; design batch policy for record vs infrastructure failures.
2. Explain a language guarantee versus a CPython implementation detail.
3. Give a failure mode and describe how to test it.

## 13. Real-world applications
Reliable programs distinguish invalid input from defects and clean up resources.

## 14. Practice exercises
Add domain validation errors; design batch policy for record vs infrastructure failures.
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
