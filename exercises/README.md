# Progressive Exercises

Level 1 Beginner: variables, conversions, formatted output, input validation, branches, loops, accumulators, small functions.

Level 2 Easy: package scripts, JSON/CSV, custom exceptions, comprehensions, iterators, generators. See the [Easy Practice Set](easy/README.md) for the explicit reference exercise contracts and solutions.

Level 3 Intermediate: decorators, context managers, type hints, pytest fixtures, stacks, queues, binary search, BFS/DFS, resilient HTTP client, transactional repository. See the [Intermediate Practice Set](intermediate/README.md) and its reference solutions.

Level 4 Advanced: bounded async pipeline, query plans, API boundaries, authorization, profiling.

Level 5 Interview: hash maps, two pointers, sliding windows, trees, graphs, dynamic programming; justify time and space complexity.

Level 6 Real-world: complete a [portfolio project](../projects/README.md) using issues, branches, tests, CI, docs, and operations checklist.

## Definition of done for every exercise

An exercise is not complete merely because the happy path prints the expected value. Include:

1. **Contract:** state inputs, outputs, side effects, assumptions, and invalid-input behavior.
2. **Implementation:** use clear names, small cohesive functions, and standard-library tools where appropriate.
3. **Tests:** cover a normal case, an empty/minimal case, a boundary, and a relevant failure case. Add duplicate or malformed cases when the data model permits them.
4. **Correctness:** explain why the implementation satisfies the contract; include a small trace for stateful or algorithmic work.
5. **Complexity:** state time and auxiliary-space complexity when the task processes collections or algorithms. Name assumptions such as average-case hash lookup.
6. **Run instructions:** provide the exact command(s) needed to run the program and tests from a clean environment.
7. **Reflection:** compare one alternative and explain why you chose this design.

## Level-specific acceptance criteria

- **Level 1 — Beginner:** demonstrate correct normal output; reject or safely handle invalid input; test at least one boundary; keep calculations separate from interactive input/output when applicable.
- **Level 2 — Easy:** preserve data types and serialization semantics; handle malformed records without silently corrupting valid records; test missing/empty input and document error behavior.
- **Level 3 — Intermediate:** test protocol and edge-case behavior, not just one implementation; preserve decorator metadata; restore context-managed state after both normal and exceptional exits; test algorithms on empty, singleton, duplicate, and not-found inputs.
- **Level 4 — Advanced:** define resource bounds and cancellation/failure behavior; test timeouts, duplicate requests, partial failures, and cleanup; explain transaction and concurrency assumptions.
- **Level 5 — Interview:** clarify constraints first; present a baseline; implement a correct solution; test edge cases; justify complexity; explain an alternative and its trade-offs.
- **Level 6 — Real-world project:** meet the project README's functional requirements; provide reproducible setup, automated tests, CI, documentation, security considerations, and operational notes appropriate to the project.

## What counts as a solution

The repository currently provides exercise prompts, runnable chapter examples, and evaluation rubrics; it does not provide a complete reference implementation for every exercise prompt. A chapter example is a teaching demonstration, not automatically a solution to a separate exercise. Use the rubric in [assessments/evaluation-rubrics](../assessments/evaluation-rubrics/README.md) to evaluate independent work. When adding a reference solution, include its tests, expected behavior, complexity analysis, and explanation; do not publish code without the reasoning that makes it teachable.

## Suggested submission format

~~~text
exercise-name/
    README.md       # contract, assumptions, run instructions
    src/            # implementation
    tests/          # normal, boundary, and failure cases
    notes.md        # correctness argument, complexity, alternatives
~~~

Keep the solution proportionate: a small exercise may use one .py file and one test file. Do not create package structure just to imitate the template.