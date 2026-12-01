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

## 14. Name binding, identity, and object lifetime

Python variables are names bound to objects; they are not typed storage boxes that contain values. Assignment usually changes a binding, while mutation changes an existing object.

~~~python
first = [1, 2]
alias = first
first = [3, 4]
alias.append(5)

print(first)  # [3, 4]
print(alias)  # [1, 2, 5]
~~~

Execution and memory model:

~~~text
Before rebinding:
first ─┐
       ├──> list object [1, 2]
alias ─┘

After first = [3, 4]:
first ─────> list object [3, 4]
alias ─────> list object [1, 2, 5]
~~~

1. The first assignment creates a list object and binds the name first to it.
2. The second assignment binds alias to the same object; it does not copy the list.
3. Rebinding first creates/binds a different list. alias still refers to the original.
4. append mutates the original list, so the mutation is visible through alias.

The is operator tests object identity; == tests equality as defined by the objects. Use identity for singleton checks such as value is None, not to compare ordinary numbers or strings. id() returns an identity value whose exact meaning is implementation-dependent; in CPython it is commonly related to an object's address during its lifetime, but code must not depend on that.

### Namespaces and the LEGB lookup rule

For a name used inside a function, Python's common lookup order is Local, Enclosing, Global, Builtins (LEGB). global and nonlocal change which binding an assignment targets; they do not make objects global or copy them.

~~~python
rate = 0.10

def make_pricer():
    discount = 0.05

    def price(amount):
        return amount * (1 - discount) * (1 + rate)

    return price

calculate = make_pricer()
print(calculate(100))
~~~

The returned function retains access to the enclosing discount binding through a closure cell even after make_pricer has returned. Its global rate is resolved in the module namespace when the function runs. A frame is an execution context; a closure is a mechanism for retaining references to enclosing bindings.

## 15. Code objects, function objects, and frames

A function object is not the same thing as its code object. A function includes a reference to code plus globals, defaults, annotations, and possibly closure cells. A code object describes compiled code and metadata. A frame represents a particular execution of code with local state and a current instruction position.

~~~python
def add_tax(amount, rate=0.1):
    total = amount * (1 + rate)
    return total

function = add_tax
code = function.__code__

print(function.__name__)
print(code.co_varnames)
print(code.co_consts)
print(code.co_argcount)
~~~

- function.__code__ exposes the code object for inspection.
- co_varnames describes local and argument names; its exact layout is an implementation detail.
- co_consts contains constants referenced by the compiled code.
- co_argcount reports the positional argument count represented by the code object.

Use documented introspection APIs for diagnostics and tooling. Do not modify code-object internals or assume the layout is stable across Python versions.

## 16. Bytecode and the evaluation loop

The Python compiler translates source into bytecode instructions. CPython's interpreter evaluates those instructions, maintaining execution state and calling object protocols for operations such as addition, iteration, attribute access, and function calls.

The simplified model is:

~~~text
.py source
   |
   v
parser and compiler
   |
   v
code object
   |  bytecode + constants + names
   v
interpreter / evaluation loop
   |
   +--> frame state
   +--> Python objects
   +--> C functions / extension code
   |
   v
result or exception
~~~

Modern CPython versions may specialize or adapt instructions while code runs. This is one reason disassembly can differ by version and runtime state. The dis module is a diagnostic tool, not a promise that a particular opcode will always be emitted.

## 17. Reference counting, finalization, and cycles

Reference counting explains many object lifetimes in CPython, but application code should not rely on an object's destructor running at a precise moment. Cycles, interpreter shutdown, resurrection, implementation differences, and finalizer ordering make such assumptions unsafe.

Prefer explicit resource management:

~~~python
from pathlib import Path

path = Path("report.txt")
with path.open("w", encoding="utf-8") as file:
    file.write("complete")
~~~

The context manager closes the file when the block exits, including when an exception is raised. This is more reliable than expecting garbage collection to close it eventually.

The gc module can help inspect or collect cyclic garbage, but forcing collections in ordinary business logic is rarely a good design. Weak references are useful when an observer/cache must not keep an otherwise-unused object alive; they are not a replacement for a clear ownership model.

## 18. Practical lab: inspect a closure and trace allocations

~~~python
import dis
import tracemalloc


def make_multiplier(factor: int):
    def multiply(value: int) -> int:
        return value * factor

    return multiply


tracemalloc.start()
multiply_by_three = make_multiplier(3)
results = [multiply_by_three(number) for number in range(10_000)]
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()

print(multiply_by_three.__closure__[0].cell_contents)  # 3
print(results[:3])  # [0, 3, 6]
print(f"current={current:,}; peak={peak:,}")
dis.dis(multiply_by_three)
~~~

Line-by-line execution:
1. make_multiplier creates a local binding named factor.
2. The nested function refers to factor, so Python preserves the binding in a closure cell.
3. Returning multiply does not destroy the captured value; the returned function still refers to the cell.
4. tracemalloc.start() begins tracing Python memory allocations.
5. The list comprehension calls the closure 10,000 times and creates a result list.
6. get_traced_memory() returns current and peak traced allocation sizes; these are not total process RSS.
7. __closure__ and cell_contents expose closure information for inspection.
8. dis.dis displays implementation-specific bytecode for the function.

Expected functional results are stable, but allocation numbers and bytecode are environment-dependent. This is a learning experiment, not a performance benchmark.

## 19. GIL, threads, and free-threaded CPython: a careful mental model

The GIL is an interpreter implementation mechanism, not a substitute for application synchronization. In a conventional GIL-enabled CPython build, only one thread at a time executes Python bytecode under the lock, but threads can still interleave around I/O, blocking calls, and extension code that releases the GIL. A compound operation over shared mutable state can still be logically unsafe.

Free-threaded CPython builds change the concurrency model and introduce their own compatibility and performance considerations. Do not assume that a build is free-threaded merely because the Python version supports such a build. Inspect the actual interpreter/build documentation and test the libraries used by the application.

Use locks, queues, immutable messages, or ownership transfer to make shared-state rules explicit. Choose threads for I/O concurrency, processes for CPU parallelism when process overhead is justified, and native/vectorized libraries when they provide an appropriate optimized operation.

## 20. Performance and memory investigation checklist

1. Reproduce the issue with a small representative input.
2. Record Python implementation, version, build, OS, and dependency versions.
3. Profile CPU time with cProfile or an appropriate sampling profiler.
4. Trace Python allocations with tracemalloc.
5. Measure process/container memory separately if native buffers or extensions are involved.
6. Look for retained references, unbounded caches, queues, and accidental materialization.
7. Change one thing and rerun the same workload.
8. Verify output correctness and memory behavior, not just elapsed time.

## 21. Additional common misconceptions

- A Python name is not a C-style typed memory slot.
- del name removes a binding; it does not guarantee immediate process memory reduction.
- sys.getsizeof reports shallow object size, not the full object graph.
- gc.collect() is not a universal memory-leak fix.
- The GIL does not protect application invariants.
- A frame/stack/heap diagram is a teaching model, not a portable memory-layout contract.

## 22. Mastery exercises

**Level 1 — Beginner**
1. Explain the difference between rebinding and mutation using two aliases.
2. Explain is versus == and give one correct use of is.

**Level 2 — Intermediate**
1. Write a closure that captures a configurable tax rate.
2. Inspect its __closure__ and explain what the cell contains.
3. Disassemble a function and explain why opcode names should not be asserted in portable tests.

**Level 3 — Advanced**
1. Create a reference cycle and inspect it with gc in an isolated process.
2. Use tracemalloc to compare a list-producing function with a generator-based consumer.
3. Explain why sys.getsizeof and RSS answer different questions.

**Level 4 — Interview**
1. Explain the source-to-bytecode-to-frame execution path.
2. Compare a function object, code object, frame, and closure cell.
3. Explain reference counting and why cyclic GC is needed.
4. Describe how the GIL affects CPU-bound threads and why synchronization is still required.

**Level 5 — Real-world investigation**
Create a small service that appears to leak memory. Form a hypothesis, capture allocation snapshots, inspect object references, distinguish Python allocations from native/process memory, and write a report that separates confirmed evidence from assumptions.

## Chapter 23 summary

CPython is a concrete implementation of Python. Its compiler creates code objects, its interpreter evaluates bytecode in frames, and its object model uses references and namespaces. Reference counting and cyclic garbage collection help manage object lifetime, while allocator behavior explains why process memory may remain high. These details are powerful diagnostic tools, but they are not permission to depend on private implementation behavior.



## 23. The compilation pipeline in more detail

The source-to-execution diagram hides several distinct phases. A simplified CPython path is:

```text
source bytes
   |
   v
decode + tokenize
   |
   v
parse tokens into syntax structure
   |
   v
AST validation / compiler
   |
   v
code object
   |
   v
frame evaluation
   |
   v
operations on Python objects
```

The parser checks grammar and builds an abstract syntax tree (AST). The compiler turns the AST into code objects. A code object is reusable executable metadata; each call to a function creates a new execution context. Imports may load, compile, and cache module code according to the import system and bytecode-cache rules.

You can inspect the AST with the `ast` module and bytecode with `dis`. Both are diagnostic interfaces with version-dependent details. A syntax tree is not a live execution trace, and bytecode is not source code with one instruction per line.

## 24. Function object, code object, frame, and closure cell

These objects answer different questions:

| Concept | What it represents |
|---|---|
| Function object | Callable object, with code, globals, defaults, annotations, and possibly closure cells |
| Code object | Compiled instructions and metadata such as constants and names |
| Frame | One active or inspectable execution context for code |
| Closure cell | A retained binding used by a nested function for an enclosing-scope variable |

A function can be called many times. Its code object is generally shared across those calls, while each active call has its own execution state. Recursive calls therefore have distinct frames even though they execute the same code object.

A closure retains a binding, not a frozen copy of a value. If the enclosing variable is rebound through `nonlocal`, nested functions that share that cell observe the updated binding.

## 25. The evaluation stack and interpreter operations

CPython bytecode instructions are evaluated using interpreter-managed execution state. Historically, many instructions have been described using a value stack: operations consume operands and push results. This is a useful mental model, but exact frame layout and interpreter implementation change across releases.

For example, an expression such as `left + right` does not mean “add two machine integers” in every case. Python's data model may dispatch to methods such as `__add__` or `__radd__`, return a new object, or raise an exception. The same bytecode-level operation can therefore trigger very different user-defined behavior depending on operand types.

The interpreter also handles exceptions, jumps, function calls, and object protocols. Bytecode is best understood as a compact instruction stream that drives these runtime operations—not as a stable assembly language for application developers.

## 26. Adaptive specialization and bytecode evolution

Recent CPython versions have used adaptive interpreter techniques: frequently executed operations may be specialized based on observed runtime types and patterns. This can reduce dispatch or lookup costs for common cases. The details, thresholds, and visible disassembly are version-specific.

Use `dis.dis(..., adaptive=True)` only when the running Python version supports that argument. Compare results only within a known interpreter build and warm-up procedure. Do not make correctness depend on specialization, and do not assert a particular specialized opcode in cross-version tests.

This is analogous in broad intent to runtime optimization in JIT-based virtual machines, but it does not make CPython bytecode or its execution model identical to the JVM or a JavaScript engine.

## 27. Object model: identity, type, and value

Every ordinary Python object has identity, a type, and a value:
- **Identity** distinguishes one object from another during its lifetime.
- **Type** determines supported operations and behavior.
- **Value** is the information represented by the object.

Names are references bound in namespaces. Multiple names can refer to the same mutable object. Rebinding one name does not rebind other names; mutating the shared object is visible through all references to it.

```text
namespace A            heap-like object graph
+---------+            +------------------+
| left    |----------->| list [1, 2]      |
| alias   |----+       +------------------+
+---------+    |
               +------> same object
```

The “heap” label is a conceptual model. Python does not promise that a particular object lives at a particular physical address or in a specific allocator region.

## 28. Reference counting: useful model, careful interpretation

In conventional CPython, reference counts are a central part of object lifetime management. New references and removed references update ownership bookkeeping. When an object's count reaches zero, CPython can usually deallocate it promptly.

However:
- Temporary references created by the interpreter or C API can affect observed counts.
- Some objects may be immortal or use specialized lifetime strategies in particular CPython versions/builds.
- The exact refcount is not a portable ownership API.
- Deallocation and returning memory to the operating system are different events.
- Finalizers can execute arbitrary code and may complicate object lifetime.

`sys.getrefcount(obj)` itself creates a temporary reference in CPython, so its result is not an intuitive “number of variables.” Use it only for carefully controlled implementation experiments.

## 29. Cyclic garbage collection

Reference counting cannot reclaim an unreachable cycle because objects in the cycle keep references to one another. CPython's cyclic collector supplements reference counting by finding groups of container objects that are reachable only from within the group.

The `gc` module offers diagnostic and control functions such as `gc.get_stats()`, `gc.get_objects()`, `gc.is_tracked()`, and `gc.collect()`. These are implementation-oriented tools; the tracked-object set is not a complete inventory of every object or every byte of process memory.

Do not add explicit collection calls as a default “memory fix.” First establish whether objects are genuinely unreachable, retained by caches/registries/callbacks, or merely held in allocator arenas. Resource handles such as files and sockets should be closed explicitly with context managers rather than waiting for garbage collection.

## 30. Allocators, object size, and process memory

Several different quantities are often confused:
- `sys.getsizeof(obj)`: shallow size reported for one object, not all referenced objects.
- `tracemalloc`: traced Python allocations made while tracing is active.
- RSS: resident physical memory mapped into a process.
- Container memory: an operational measure that may include accounting and limits beyond one Python object graph.

CPython has allocator layers and may keep arenas or memory pools available for reuse. Releasing an object can make its memory reusable by the interpreter without immediately reducing RSS. Native extensions may allocate memory outside the allocations traced by `tracemalloc`.

To investigate memory growth, combine allocation snapshots, object/reference inspection, and process/container metrics. Ask whether memory is growing without bound, reaching a stable high-water mark, or being retained intentionally by a cache or queue.

## 31. C API and extension boundaries

The CPython C API allows extension code to interact with Python objects. It introduces ownership rules: some APIs return new references, some return borrowed references, and callers must follow the documented reference-management contract. Incorrect reference handling can cause leaks, premature deallocation, or crashes.

The Stable ABI (when an extension deliberately targets it) can reduce coupling to particular CPython versions, but not every API is available through it. The Limited API and Stable ABI have trade-offs in functionality and compatibility. Extension authors should follow the documentation for the exact Python versions and API tier they support.

Do not manually manipulate object reference counts from ordinary Python code. In C extensions, prefer the documented macros/functions and ownership conventions rather than guessing from implementation source.

## 32. The GIL: what it does and does not promise

The Global Interpreter Lock is a property of particular CPython builds, not a universal property of Python. In a conventional GIL-enabled build, it coordinates access to interpreter state and constrains simultaneous execution of Python bytecode by multiple threads. Blocking I/O and some native operations can release it.

The GIL does **not**:
- Make a multi-step business invariant atomic.
- Prevent race conditions involving shared mutable state.
- Guarantee deterministic thread scheduling.
- Make CPU-bound Python threads scale linearly across cores.
- Remove the need for locks around compound operations.

A free-threaded CPython build changes the interpreter's threading implementation and can alter performance and extension compatibility. Confirm the actual build rather than inferring it from the major/minor Python version. Code intended for concurrent execution should use explicit synchronization or avoid shared mutable state.

## 33. Debugging with internal inspection tools

| Question | Useful tool | Caution |
|---|---|---|
| What bytecode was produced? | `dis` | Version/build-specific |
| What syntax structure was parsed? | `ast` | AST shape can evolve |
| What is a function's code metadata? | `function.__code__` | Introspection, not a stable mutation API |
| What objects are tracked by cyclic GC? | `gc` | Not a full heap census |
| Where were Python allocations made? | `tracemalloc` | Not all native/process memory |
| What is shallow object size? | `sys.getsizeof` | Does not recursively count referenced objects |
| Which interpreter is running? | `platform.python_implementation()`, `sys.version` | Record build/platform too |

A good bug report includes a minimal reproduction, interpreter implementation/version, build details, operating system, dependency versions, expected behavior, observed behavior, and measurements. Separate observations from hypotheses.

## 34. Memory and execution trace: closure lifetime

```text
make_multiplier(3) call
       |
       v
local binding factor = 3
       |
       v
nested function references factor
       |
       v
closure cell retains binding
       |
       v
function returned to caller
       |
       +---- make_multiplier frame ends
       |
       v
returned function still references closure cell
       |
       v
call function(10) -> 30
```

The outer call can finish while the captured binding remains alive because the returned function retains a reference to the closure cell. Once no reachable object refers to the function/cell, those objects can become eligible for reclamation according to the implementation's memory-management rules.

## 35. Practice progression and assessment

**Level 1 — Beginner**
1. Draw two names pointing to one list, then show what changes after rebinding one name.
2. Explain the difference between identity and equality.
3. Explain why deleting a name does not necessarily destroy the object.

**Level 2 — Intermediate**
1. Inspect a function's `__code__`, `co_varnames`, and `co_consts`.
2. Write a closure and inspect its closure cell.
3. Use `dis` to compare two functions with the same result but different source structure.

**Level 3 — Advanced**
1. Create an unreachable reference cycle and verify collection with weak references.
2. Compare shallow size, traced allocations, and process RSS.
3. Investigate an allocation snapshot and explain what it does not measure.

**Level 4 — Interview**
1. Trace source through parsing, compilation, code object, and frame evaluation.
2. Distinguish a function object from a code object and a frame.
3. Explain why refcounting cannot reclaim a cycle.
4. Explain why the GIL is not a correctness guarantee for shared mutable state.

**Level 5 — Real-world project**
Build a small memory-diagnostic script for a controlled workload. Record interpreter metadata, take tracemalloc snapshots, inspect selected object references, measure process memory externally, and produce a report separating Python-level findings from CPython-specific observations.

**Flashcards**
- Q: What is a code object? A: Compiled code and associated execution metadata.
- Q: What is a frame? A: The execution context for a particular code invocation.
- Q: What is a closure cell? A: A retained binding for a free variable captured by a nested function.
- Q: Why does cyclic GC exist? A: Reference counting alone cannot reclaim unreachable cycles.
- Q: What does `sys.getsizeof` omit? A: The sizes of objects referenced by the object being measured.
- Q: Does the GIL make compound operations race-free? A: No; application invariants still need synchronization.

**Mini quiz**
1. Can two calls to one function share a code object but have distinct frames?
2. Why can a closure outlive the call that created it?
3. Why might `gc.collect()` fail to reduce RSS?
4. Why should application tests avoid asserting exact bytecode?
5. What must an extension author know about borrowed and new references?

**Challenge**
Investigate a memory-growth symptom in a toy service. Determine whether the cause is a retained reference, unbounded cache/queue, native allocation, or allocator high-water mark. Demonstrate the evidence, write a minimal regression test if appropriate, and state which conclusions are CPython-specific.

## Official documentation

- [Execution model](https://docs.python.org/3/reference/executionmodel.html)
- [Data model](https://docs.python.org/3/reference/datamodel.html)
- [`dis` bytecode disassembler](https://docs.python.org/3/library/dis.html)
- [`ast` abstract syntax trees](https://docs.python.org/3/library/ast.html)
- [`gc` garbage collector interface](https://docs.python.org/3/library/gc.html)
- [`tracemalloc` memory allocation tracing](https://docs.python.org/3/library/tracemalloc.html)
- [CPython memory management](https://docs.python.org/3/c-api/memory.html)
- [CPython reference counting](https://docs.python.org/3/c-api/refcounting.html)
- [CPython C API: Stable ABI](https://docs.python.org/3/c-api/stable.html)
