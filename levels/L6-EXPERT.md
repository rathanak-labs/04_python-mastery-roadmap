# L6 — Expert

## Goal
Understand Python runtime behavior deeply enough to investigate performance and implementation questions.

## Learn
- CPython source organization and release/version awareness.
- Source-to-bytecode pipeline, AST, code objects, frames, dis.
- Name binding, namespaces, identity, references, refcounts.
- Cyclic garbage collector and memory allocation.
- GIL and interpreter concurrency behavior, noting version/build changes.
- Profiling, benchmarking, tracing, memory measurement, C extension basics.

## Evidence
- Bytecode/AST experiments with Python version recorded.
- Measured performance investigation with reproducible workload.
- Explanation of reference behavior and cyclic-GC example.
- Clear distinction between Python semantics and CPython implementation.

## Gate
Form a hypothesis, inspect evidence, run a controlled experiment, and write a version-qualified explanation.
