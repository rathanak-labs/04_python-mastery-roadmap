# Python Mastery — Research-Expanded Textbook

A 25-chapter learning program combining Python language mastery, computer-science foundations, backend engineering, data work, and production practices.

## Study method
1. Read the learning outcomes and mental model.
2. Understand **why** the feature exists before memorizing syntax.
3. Read the internal model and separate language guarantees from CPython details.
4. Predict each code example's output before running it.
5. Follow the line-by-line walkthrough and trace names, objects, frames, state, and resource lifetimes.
6. Run the corresponding [runnable example](examples/README.md).
7. Complete the practice lab, tests, and challenge.
8. Explain complexity, failure cases, and trade-offs as if in a technical interview.
9. Record evidence in [PROGRESS.md](../PROGRESS.md).

## Chapters

| # | Chapter | Main topic |
|---:|---|---|
| 01 | [Python Fundamentals](chapters/01-python-fundamentals.md) | Names, objects, types, memory |
| 02 | [Control Flow](chapters/02-control-flow.md) | Branching and iteration |
| 03 | [Functions](chapters/03-functions.md) | Callables, scope, closures |
| 04 | [Modules & Packages](chapters/04-modules-and-packages.md) | Imports and package design |
| 05 | [Object-Oriented Programming](chapters/05-object-oriented-programming.md) | Classes, composition, descriptors |
| 06 | [File Handling](chapters/06-file-handling.md) | Paths, streams, encodings |
| 07 | [Exception Handling](chapters/07-exception-handling.md) | Exception propagation and recovery |
| 08 | [Iterators & Generators](chapters/08-iterators-and-generators.md) | Iterator protocol and lazy evaluation |
| 09 | [Decorators](chapters/09-decorators.md) | Higher-order functions and wrappers |
| 10 | [Context Managers](chapters/10-context-managers.md) | Resource lifetime and cleanup |
| 11 | [Type Hints](chapters/11-type-hints.md) | Static contracts and protocols |
| 12 | [Testing](chapters/12-testing.md) | Tests, fixtures, and isolation |
| 13 | [Data Structures & Algorithms](chapters/13-data-structures-and-algorithms.md) | Structures, algorithms, complexity |
| 14 | [Concurrency](chapters/14-concurrency.md) | Threads, processes, async I/O |
| 15 | [Networking](chapters/15-networking.md) | TCP, HTTP, TLS, retries |
| 16 | [Databases](chapters/16-databases.md) | SQL, indexes, transactions |
| 17 | [Web Development](chapters/17-web-development.md) | HTTP APIs and security |
| 18 | [Data Analysis](chapters/18-data-analysis.md) | NumPy, pandas, data quality |
| 19 | [Visualization](chapters/19-visualization.md) | Chart design and Matplotlib |
| 20 | [Machine Learning Basics](chapters/20-machine-learning-basics.md) | Model evaluation and leakage |
| 21 | [Design Patterns](chapters/21-design-patterns.md) | SOLID and common patterns |
| 22 | [Performance Optimization](chapters/22-performance-optimization.md) | Profiling and measurement |
| 23 | [CPython Internals](chapters/23-cpython-internals.md) | CPython execution and memory |
| 24 | [Software Architecture](chapters/24-software-architecture.md) | Boundaries and system design |
| 25 | [Production Best Practices](chapters/25-production-best-practices.md) | Deployment, security, operations |

## Runnable examples
See [textbook/examples](examples/README.md). The first five examples use only the standard library. Later examples identify optional dependencies and external-I/O behavior.

## Research and accuracy
See [Research References and Editorial Notes](REFERENCES.md). The chapter reading lists link to official Python documentation, PEPs, and primary project documentation. Examples target Python 3.11+ unless explicitly stated. Third-party dependencies are labeled. CPython implementation details are not presented as universal language guarantees.

## Learning roadmap
This textbook complements the concise [curriculum](../curriculum/), progressive [exercises](../exercises/), [projects](../projects/), and [assessments](../assessments/). Reading alone is not completion; demonstrate understanding through code, tests, and explanations.
