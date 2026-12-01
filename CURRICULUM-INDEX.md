# Curriculum Index and Numbered Repository Plan

Navigation companion to [README](README.md).

## Practice labs

| Repo | Repository | Focus |
|---|---|---|
| 04_01 | `04_01_programming-computational-thinking` | Algorithms, decomposition, pseudocode |
| 04_02 | `04_02_python-environment-first-programs` | CPython, REPL, scripts, venv, pip |
| 04_03 | `04_03_values-names-types-operators` | Objects, references, identity, mutability |
| 04_04 | `04_04_control-flow-program-logic` | Conditions, loops, invariants |
| 04_05 | `04_05_functions-scope-recursion` | Parameters, LEGB, closures, recursion |
| 04_06 | `04_06_core-collections-data-structures` | Containers, comprehensions, copying |
| 04_07 | `04_07_modules-packages-tooling` | Imports, packages, environments, tooling |
| 04_08 | `04_08_files-serialization-exceptions` | Files, CSV/JSON, exception handling |
| 04_09 | `04_09_object-oriented-python-data-model` | Classes, composition, dataclasses, protocols |
| 04_10 | `04_10_iterators-generators-decorators-context-managers` | Iteration, lazy evaluation, decorators, resources |
| 04_11 | `04_11_type-hints-api-design` | Generics, Protocol, TypedDict, static checking |
| 04_12 | `04_12_testing-debugging-quality` | pytest, mocks, logging, CI |
| 04_13 | `04_13_algorithms-data-structures` | Big O, searching, sorting, trees, graphs |
| 04_14 | `04_14_databases-sql-persistence` | SQL, PostgreSQL, transactions, migrations |
| 04_15 | `04_15_networking-http-web-apis` | HTTP, REST, FastAPI, validation, security |
| 04_16 | `04_16_concurrency-async-programming` | Threads, processes, asyncio, queues |
| 04_17 | `04_17_data-engineering-analytics-ml` | NumPy, pandas, ETL, visualization, ML |
| 04_18 | `04_18_architecture-performance-cpython-internals` | Architecture, profiling, bytecode, memory, GC |

## Portfolio projects

| Repo | Name | Focus |
|---|---|---|
| 04_19 | `04_19_task-management-api` | API, persistence, auth, tests |
| 04_20 | `04_20_ecommerce-backend` | Transactions, inventory, order invariants |
| 04_21 | `04_21_async-service-platform` | asyncio, queues, retries, observability |
| 04_22 | `04_22_data-engineering-pipeline` | Ingestion, transformation, quality |
| 04_23 | `04_23_ai-enabled-backend` | AI integration, evaluation, privacy |
| 04_24 | `04_24_distributed-systems-lab` | Messaging, idempotency, consistency |
| 04_25 | `04_25_python-mastery-capstone` | Independent architecture and delivery |

## Learning gates

- **A Foundations:** 04_01–04_04. Explain algorithms, Python execution, names, values, and flow.
- **B Core programming:** 04_05–04_09. Build modular programs and model a domain.
- **C Pythonic engineering:** 04_10–04_13. Use protocols, typing, tests, and complexity reasoning.
- **D Data and APIs:** 04_14–04_15. Ship a tested API backed by relational data.
- **E Concurrency and data:** 04_16–04_17. Demonstrate safe async work and reproducible pipelines.
- **F Internals and architecture:** 04_18. Explain measured decisions and CPython behavior.
- **G Engineering:** build 04_19–04_25 and explain failure/recovery trade-offs.

## Standard README checklist

Purpose and outcomes; prerequisites; requirements and acceptance criteria; technology rationale; supported Python version; environment setup; `.env.example` placeholders; install/run/lint/type-check/test commands; migrations and seed instructions; CLI/API examples; failure tests; architecture and limitations; completion checklist.

A project is done when it runs from a clean setup, meets acceptance criteria, tests critical behavior and failures, contains no real secrets, and explains how and why it works. Production projects also document health checks, observability, deployment, rollback, recovery, cost, and security.
