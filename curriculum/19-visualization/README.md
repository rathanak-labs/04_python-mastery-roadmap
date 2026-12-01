# Visualization: Matplotlib & Plotly

## 1. Definition
Visualization encodes data to reveal patterns and communicate.

## 2. Why it exists
Tables hide trends, distributions, relationships, and outliers.

## 3. Problem solved
Tables hide trends, distributions, relationships, and outliers. Learn when this tool is appropriate and when a simpler alternative is better.

## 4. Python internals
Matplotlib uses figure/axes artist hierarchy; Plotly builds declarative figures.

## 5. Syntax and concepts
Chart selection, scales, labels, uncertainty, figures/axes, interactivity, accessibility.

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
Data maps to position, length, color, shape; axes determine interpretation.
Resolve names in the active namespace; dispatch operations by object type/protocol; produce a value, mutation, or exception. CPython reclaims most objects through reference counting and handles cycles with cyclic GC.

## 9. Common mistakes
Truncated axes, too many colors, missing units, correlation as causation.

## 10. Best practices
Use readable names, explicit behavior, small cohesive units, and tests. Prefer simple designs; follow PEP 8 and validate untrusted input.

## 11. Performance
State time and space complexity where relevant. Big-O describes growth, not every real cost; measure representative workloads.

## 12. Interview questions
1. Create KPI report and interactive dashboard; explain interpretation risks.
2. Explain a language guarantee versus a CPython implementation detail.
3. Give a failure mode and describe how to test it.

## 13. Real-world applications
Tables hide trends, distributions, relationships, and outliers.

## 14. Practice exercises
Create KPI report and interactive dashboard; explain interpretation risks.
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
