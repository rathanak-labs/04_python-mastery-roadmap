# Learning Method

## Seven-step mastery loop
1. Why: define the problem and when the feature is not appropriate.
2. Mental model: explain object, namespace, call, memory, protocol, or system behavior.
3. Predict: write expected output and state changes before running code.
4. Implement: recreate a minimal example from scratch.
5. Test and break: cover normal, boundary, invalid, and failure cases.
6. Apply: use the concept in a lab or project.
7. Teach back: explain mechanism, trade-offs, and real-world use without notes.

## Environment
    python --version
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install pytest ruff mypy

On Windows PowerShell activate with .venv\Scripts\Activate.ps1. Keep environments local; commit dependency declarations, not environment folders.

## CPython mental model
Source is compiled to code objects/bytecode; interpreter evaluates frames. Names are bindings in namespaces and refer to objects. Objects have identity and type. Reference counting reclaims most objects; cyclic GC handles unreachable cycles. These are CPython details, not guarantees for every Python implementation.

    namespace                  conceptual object storage
    name --------------------> object (type + identity + state)
    other_name --------------> same object
    caller frame -> callee frame -> return value -> caller resumes

C makes allocation and pointers explicit. Java has statically declared reference types and a managed runtime. JavaScript has dynamic objects but different coercion/event-loop semantics. PHP has distinct value/reference and request lifecycle rules. Similar names do not imply identical behavior.

Quality baseline: PEP 8, readable names, cohesive functions, explicit side effects, typed public interfaces, runtime validation, edge-case tests, safe logging, and no credentials in git.
