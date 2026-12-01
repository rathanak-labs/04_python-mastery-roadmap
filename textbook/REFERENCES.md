# Research References and Editorial Notes

This textbook was researched against primary documentation and maintained project references. Chapter-specific reading lists are included at the end of each chapter. The links below are cross-cutting references for the full curriculum.

## Python language and runtime
- [The Python Tutorial](https://docs.python.org/3/tutorial/) — introductory language concepts and standard-library tour.
- [The Python Language Reference](https://docs.python.org/3/reference/) — formal syntax and semantics.
- [The Python Data Model](https://docs.python.org/3/reference/datamodel.html) — object identity, types, special methods, descriptors, and coroutines.
- [The Execution Model](https://docs.python.org/3/reference/executionmodel.html) — namespaces, name binding, scopes, and execution frames.
- [Python Standard Library](https://docs.python.org/3/library/) — official API reference.
- [CPython C API: Memory Management](https://docs.python.org/3/c-api/memory.html) and [Reference Counting](https://docs.python.org/3/c-api/refcounting.html) — implementation-level memory details.
- [dis for Python 3.11](https://docs.python.org/3.11/library/dis.html) — version-scoped bytecode inspection; bytecode is an implementation detail.

## Python conventions, typing, and packaging
- [PEP 8](https://peps.python.org/pep-0008/) — style conventions.
- [PEP 20](https://peps.python.org/pep-0020/) — Zen of Python.
- [PEP 484](https://peps.python.org/pep-0484/) — type hints.
- [PEP 544](https://peps.python.org/pep-0544/) — structural subtyping with Protocol.
- [Python Typing Documentation](https://docs.python.org/3/library/typing.html) — current typing APIs.
- [Python Packaging User Guide](https://packaging.python.org/en/latest/) — project packaging, builds, and distribution.

## Testing and engineering
- [unittest](https://docs.python.org/3/library/unittest.html) — standard-library testing framework.
- [pytest documentation](https://docs.pytest.org/en/stable/) — fixtures, parametrization, temporary paths, and plugins.
- [Python profiling](https://docs.python.org/3/library/profile.html) and [timeit](https://docs.python.org/3/library/timeit.html) — measurement tools.
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) — secret lifecycle, least privilege, rotation, and audit.
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/) — API security risks.

## Backend, databases, data, and ML
- [FastAPI Tutorial](https://fastapi.tiangolo.com/tutorial/) — typed HTTP APIs and dependency injection.
- [Django Database Transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/) — atomicity and transaction boundaries.
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html) — DB-API and SQLite transaction behavior.
- [NumPy User Guide](https://numpy.org/doc/stable/user/) — arrays, broadcasting, copies, and views.
- [pandas User Guide](https://pandas.pydata.org/docs/user_guide/) — indexing, missing data, and groupby.
- [Matplotlib Quick Start](https://matplotlib.org/stable/users/explain/quick_start.html) — Figure, Axes, and Artist model.
- [scikit-learn Common Pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) — leakage-safe model workflows.
- [scikit-learn Model Evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) — metrics and evaluation.

## Editorial and compatibility policy
1. Python language guarantees are distinguished from CPython implementation details.
2. Examples target Python 3.11+ unless a chapter states otherwise.
3. Third-party packages are explicitly identified; they are not part of the Python standard library.
4. Links to rolling documentation can change as projects release new versions. Check the installed package version before relying on version-specific APIs.
5. Performance claims state assumptions and should be validated with measurements on the target workload.
6. This textbook is educational material, not a substitute for security, legal, medical, or operational review in high-impact deployments.
