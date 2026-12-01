# Chapter 23 — CPython Internals

**Level:** Advanced · **Prerequisites:** Chapters 01–22 · **Python:** 3.11+ concepts, implementation details vary by release

## Learning outcomes
Describe the source-to-bytecode path, distinguish language guarantees from CPython behavior, inspect code objects and frames, explain reference counting/cyclic GC at a high level, and reason about memory allocation and the GIL without relying on folklore.

## 1. Python the language versus CPython
Python is a language specification and ecosystem. CPython is an implementation written primarily in C. Other implementations may use different execution strategies. When you learn an internal detail, label it:
- **Language guarantee:** programs can rely on the documented behavior.
- **CPython implementation detail:** useful for understanding CPython but not portable.
- **Version-specific detail:** may change between CPython releases.

This distinction prevents implementation observations from becoming accidental dependencies.

## 2. Compilation and execution
A simplified CPython pipeline:

~~~text
source text
    |
tokenization / parsing
    |
abstract syntax tree
    |
compiler
    |
code object (bytecode + constants + names)
    |
frame evaluation
    |
Python objects and results
~~~

The compiler turns source into code objects. A code object stores executable metadata such as bytecode, constants, names, and variable information. During execution, frames hold local execution state, instruction position, and evaluation stack. The interpreter evaluates bytecode operations and invokes object protocols.

## 3. Inspect bytecode with dis

~~~python
import dis

def calculate(value):
    return value * 2 + 1

dis.dis(calculate)
~~~

The output shows CPython bytecode instructions for that particular version/build. Do not memorize opcodes as a programming technique. The instruction set and specialization can change; the dis module explicitly documents bytecode as a CPython implementation detail.

## 4. Namespaces, frames, and objects
A namespace maps names to objects. Module globals live in a module namespace. Function calls create frames with local state. A closure can retain references to free variables through closure cells. Objects may outlive the frame that created them if references remain.

The stack/heap analogy is useful but simplified: CPython frames and object allocations have implementation-specific layouts. Do not infer exact memory addresses or object placement from Python-level code.

## 5. Reference counting and cyclic garbage collection
In traditional CPython builds, objects maintain reference-counting information. When references are removed and an object's count reaches zero, it can be deallocated. Reference counting alone cannot reclaim an unreachable cycle:

~~~python
left = []
right = []
left.append(right)
right.append(left)

del left
del right
~~~

After both names are deleted, the two lists still refer to each other. The cyclic garbage collector can detect and reclaim unreachable cycles. Modern CPython builds and object categories may have special cases such as immortal objects; never assume sys.getrefcount is a stable or portable measure of ownership.

## 6. Memory allocation
CPython uses allocator layers, including specialized allocation for small objects. The operating system may retain arenas/pages after Python objects are freed, so process RSS does not necessarily fall immediately. Memory lifetime, allocator reuse, fragmentation, native-extension allocations, and OS behavior all affect observed memory.

Use tracemalloc to investigate Python allocation sites. Use process-level tools for total resident memory. Treat these as different measurements.

## 7. The GIL and free-threaded builds
Historically, conventional CPython builds have used a Global Interpreter Lock that constrains simultaneous execution of Python bytecode in multiple threads. This affects CPU-bound threaded Python code, but I/O operations and native extensions may release the lock. Free-threaded CPython builds and evolving versions complicate blanket statements. Always check the exact interpreter build and version. Correctly synchronize shared mutable state regardless of assumptions about the GIL.

## 8. Common mistakes
- Treating CPython internals as language guarantees.
- Assuming id() is a portable physical memory address.
- Assuming refcount values are stable or meaningful application logic.
- Depending on object interning.
- Treating bytecode as stable across versions.
- Assuming memory freed by Python immediately returns to the OS.
- Assuming the GIL makes every compound operation race-free.

## 9. Best practices
Use internals to debug and understand performance, not as an application API. Prefer documented language behavior and public library interfaces. When investigating a CPython-specific issue, record Python version, implementation, build configuration, platform, and a minimal reproduction. Re-check internal claims after upgrading Python.

## 10. When to use / when not to use
Study CPython internals when debugging memory, profiling performance, writing extensions, or understanding language behavior deeply. Do not build application correctness around private structures, bytecode opcodes, refcount values, or allocator assumptions.

## 11. Language comparison
- **C:** CPython is implemented in C and exposes a C API; Python developers normally interact through managed objects.
- **Java:** bytecode and a virtual machine exist in both ecosystems, but CPython's bytecode/interpreter and JVM/JIT architecture differ.
- **JavaScript:** engines commonly use JIT compilation and garbage collection; implementation details vary by engine.
- **PHP:** Zend Engine executes PHP opcodes; the architecture is analogous at a broad level but has different internals.

## 12. Practice lab
1. Inspect a small function with dis.
2. Compare code objects and function objects.
3. Create a reference cycle and observe gc module behavior in an isolated experiment.
4. Use tracemalloc to find allocation hotspots.
5. Compare a Python loop with a built-in/vectorized equivalent.

**Challenge:** investigate a memory-growth issue in a controlled application. Distinguish retained references from allocator/RSS behavior, produce a minimal reproduction, and document what is portable Python behavior versus CPython detail.

## Interview check
- What is a code object?
- What state does a frame represent?
- Why is reference counting insufficient for cycles?
- Is bytecode part of the language specification?
- Does the GIL make shared state automatically safe?
- Why may RSS not drop after objects are freed?

## Further reading
- [Python data model](https://docs.python.org/3/reference/datamodel.html)
- [dis — CPython bytecode disassembler](https://docs.python.org/3.11/library/dis.html)
- [Garbage collector](https://docs.python.org/3/library/gc.html)
- [CPython reference counting C API](https://docs.python.org/3/c-api/refcounting.html)
- [CPython memory allocator](https://docs.python.org/3/c-api/memory.html)

## 13. Line-by-line worked lab: inspect bytecode carefully

~~~python
import dis

def calculate(value):
    return value * 2 + 1

dis.dis(calculate)
~~~

1. Import the disassembler.
2. Define a normal Python function.
3. Its body returns a multiplication followed by addition.
4. dis.dis reads the function's code object and displays CPython bytecode.

The exact instructions depend on CPython version and specialization state. Bytecode is for learning/debugging, not a stable interface. Compare language-level behavior before and after a version upgrade rather than asserting exact opcode sequences in application tests.
## Study checkpoint

**Key takeaways**
- CPython is an implementation, not the Python language specification.
- Code objects, frames, bytecode, reference counting, and cyclic GC explain runtime behavior.
- Internal details are version/build dependent and must not become application assumptions.

**Flashcards**
- Q: What is a code object? A: Compiled executable metadata including bytecode and constants.
- Q: Why cyclic GC? A: Reference counting alone cannot reclaim unreachable reference cycles.
- Q: Is bytecode portable? A: No; it is a CPython implementation detail that can change.

**Mini quiz**
1. What state does a frame represent?
2. Why might process RSS stay high after Python objects are freed?
3. Does the GIL make compound shared-state operations automatically safe?
