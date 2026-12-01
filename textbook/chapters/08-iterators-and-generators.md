# Chapter 08 — Iterators & Generators

**Level:** Intermediate · **Prerequisites:** Chapters 01–07 · **Python:** 3.11+

## Learning outcomes
Distinguish iterable and iterator, implement the iterator protocol, explain generator suspension, build lazy data pipelines, and manage resources safely while streaming.

## 1. Why iteration exists
Many algorithms process one item at a time. Requiring every data source to be a list would force files, database cursors, and network streams to load all values into memory. The iterator protocol separates **how values are produced** from **what the consumer does with them**.

An iterable can produce an iterator. An iterator produces the next item and remembers its current state.

## 2. Iterable versus iterator
- An iterable supports iter(obj), usually by implementing __iter__.
- An iterator implements __iter__ returning itself and __next__ returning the next value.
- When exhausted, __next__ raises StopIteration.

~~~python
values = [10, 20, 30]
iterator = iter(values)
print(next(iterator))  # 10
print(next(iterator))  # 20
print(next(iterator))  # 30
# next(iterator) now raises StopIteration
~~~

A list is reusable: iter(list) can create a new iterator. A list iterator is stateful and normally exhausted after one pass.

## 3. Write a custom iterator

~~~python
class Countdown:
    def __init__(self, start: int):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value


print(list(Countdown(3)))  # [3, 2, 1]
~~~

The object stores current state. __iter__ returns the iterator itself. __next__ either returns the next value and updates state, or signals exhaustion. Custom iterators are useful for stateful sources, but generator functions are usually simpler.

## 4. Generator functions and yield
A function containing yield is a generator function. Calling it creates a generator object; its body does not execute fully at the call. Each next request resumes execution until the next yield or function return.

~~~python
def running_totals(values):
    total = 0
    for value in values:
        total += value
        yield total


print(list(running_totals([2, 3, 5])))  # [2, 5, 10]
~~~

Execution:
1. Calling running_totals returns a generator object.
2. list requests the first value.
3. The generator frame starts; total becomes zero.
4. The loop obtains 2, adds it, then yield suspends with 2.
5. The next request resumes after yield, processes 3, and yields 5.
6. It repeats for 5, yields 10, then finishes.
7. The next request raises StopIteration and list stops.

~~~text
generator object
  | suspended frame: locals + instruction position
  | next()
  v
execute until yield
  |
return one value and suspend
  |
next() resumes from suspension point
~~~

## 5. Lazy pipelines and memory
A generator expression creates values on demand:

~~~python
numbers = range(1_000_000)
squares = (number * number for number in numbers)
even_squares = (value for value in squares if value % 2 == 0)
first_three = [next(even_squares) for _ in range(3)]
~~~

The intermediate generator does not materialize a million-element list. The final list contains only three results. Lazy evaluation can reduce memory, but it can make debugging harder and does not eliminate the time required to process values.

## 6. Resource lifetime and generator cleanup
A generator can suspend while holding resources. A generator that opens a file should use with internally so that closing or exhausting the generator releases the file. If a consumer abandons a generator early, explicitly close it or use a context manager around the resource-owning operation. Do not rely on implementation-specific garbage collection timing.

## 7. Generator send/throw and delegation
Advanced generators can receive values through send, receive exceptions through throw, and delegate iteration with yield from. These features support coroutine-like protocols and generator composition, but modern asynchronous code generally uses async def and await. Learn the basic yield/next lifecycle first.

## 8. Common mistakes
- Calling next on an exhausted iterator.
- Expecting an iterator to restart automatically.
- Accidentally materializing a generator with list() for huge data.
- Returning a value instead of yielding when streaming is intended.
- Holding files/sockets open in suspended generators.
- Sharing one iterator among consumers who expect independent traversals.

## 9. Best practices and complexity
Use iterables in public APIs when consumers should choose eager or lazy processing. Use generators for streaming, large data, and pipelines. Use a list when you need random access, repeated traversal, or a stable snapshot. Iterating n values takes O(n) time; a generator pipeline often uses O(1) additional state per stage, while a materialized list takes O(n) memory.

## 10. Language comparison
- **C:** iterators are often represented by pointer/index state; Python packages state behind the iterator protocol.
- **Java:** Iterator has hasNext/next; Python signals exhaustion with StopIteration.
- **JavaScript:** iterators also expose next and generators use yield; protocol details differ.
- **PHP:** generators use yield and foreach can consume them; Python's iterator protocol is deeply integrated into the language.

## 11. Practice lab
1. Manually call iter and next on a list.
2. Implement Countdown as a class.
3. Rewrite it as a generator function.
4. Stream lines from a large file and count matching records.
5. Chain filtering and mapping without intermediate lists.

**Challenge:** build a CSV-to-JSONL converter that streams rows, validates each row, writes valid records incrementally, and reports invalid row numbers without loading the entire source file.

## Interview check
- Iterable versus iterator?
- Why does StopIteration matter?
- When does a generator function execute?
- What state is retained while suspended?
- When is a list preferable to a generator?

## Further reading
- [Iterator types](https://docs.python.org/3/library/stdtypes.html#iterator-types)
- [Iterator protocol](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)
- [Generators](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [Python tutorial: generators](https://docs.python.org/3/tutorial/classes.html#generators)

## 12. Line-by-line worked lab: a lazy transformation

~~~python
def positive_squares(values):
    for value in values:
        if value > 0:
            yield value * value

numbers = range(-2, 4)
squares = positive_squares(numbers)
first_two = [next(squares), next(squares)]
print(first_two)  # [1, 4]
~~~

1. Calling positive_squares creates a generator object; the body has not run to completion.
2. range represents the integer sequence without constructing a list.
3. next(squares) starts/resumes the generator.
4. for requests values from the range iterator.
5. The if filters out zero and negative values.
6. yield computes and emits one square, then suspends the generator frame.
7. The next next() resumes after the previous yield.
8. The list contains only two requested outputs; later values remain unprocessed.

The generator retains its local iterator and instruction position while suspended. The pipeline uses O(1) additional state aside from the source and consumer's outputs.
## Study checkpoint

**Key takeaways**
- An iterable creates an iterator; an iterator remembers traversal state.
- A generator suspends at yield and resumes on demand.
- Laziness reduces intermediate storage but does not eliminate processing cost.

**Flashcards**
- Q: How does an iterator signal exhaustion? A: StopIteration.
- Q: When does a generator body execute? A: As the generator is advanced, not fully when it is created.
- Q: What does a suspended generator retain? A: Its frame state, locals, and instruction position.

**Mini quiz**
1. Why is an iterator usually single-pass?
2. When is a list better than a generator?
3. How can a suspended generator accidentally keep a resource alive?


## 13. Worked execution trace: generator suspension and resumption

~~~python
def events():
    print("start")
    received = yield "ready"
    print("received:", received)
    yield "done"


stream = events()
print("created")
print(next(stream))
print(stream.send("go"))
try:
    next(stream)
except StopIteration:
    print("finished")
~~~

**Expected output**

~~~text
created
start
ready
received: go
done
finished
~~~

**Execution model**
1. Calling `events()` creates a generator object. No body statements have executed yet.
2. Printing `created` happens before the generator is advanced.
3. `next(stream)` starts the generator and runs until the first `yield`.
4. The yielded string becomes the result of `next`; execution suspends at that yield expression.
5. `stream.send("go")` resumes the generator. The value `"go"` becomes the result of the suspended `yield` expression and is assigned to `received`.
6. Execution continues until the second yield, which returns `"done"` to the caller.
7. The following `next` resumes the generator, reaches the end of the function, and raises `StopIteration` to signal exhaustion.

**Memory picture**

~~~text
stream ──► generator object
              |
              +-- instruction position: suspended yield
              +-- local received: "go"
              +-- execution state: resumable
~~~

A generator's local variables persist across suspension. This is why it can act like a small state machine without manually storing every state transition in an external object.

**Important distinction:** `send(value)` cannot send a non-None value to a generator that has not started. Start it with `next(stream)` or `stream.send(None)` first.

**Complexity:** advancing one generator step is generally O(1) excluding the work performed between yields. A complete pass over n produced values is O(n); a generator retains its frame state rather than an O(n) result list.

**Practice:** add a third yield, call `close()` while suspended, and use `try/finally` inside the generator to observe cleanup.


## 14. The iterator protocol in detail

Iteration is a collaboration between a **consumer** and a **producer**. The consumer asks for one item; the producer either returns that item or reports that there are no more items.

The language-level protocol is intentionally small:

- `iter(obj)` asks an iterable for an iterator.
- `next(iterator)` asks an iterator for one item.
- An iterator's `__iter__()` returns the iterator itself.
- An iterator's `__next__()` returns one item or raises `StopIteration`.

A `for` loop uses this protocol for you. Conceptually, this:

~~~python
for item in source:
    consume(item)
~~~

behaves like this:

~~~python
iterator = iter(source)
while True:
    try:
        item = next(iterator)
    except StopIteration:
        break
    consume(item)
~~~

The second version is a teaching model, not the exact bytecode emitted by every Python version. The important behavior is the same: obtain an iterator, repeatedly request values, and stop on `StopIteration`.

**Why the distinction matters:** the iterable is the thing you can ask to start a traversal; the iterator is the stateful traversal itself. A list can create multiple independent list iterators. Two references to the same list iterator share one cursor.

~~~python
values = [10, 20, 30]
first = iter(values)
second = iter(values)

assert next(first) == 10
assert next(first) == 20
assert next(second) == 10  # independent cursor
~~~

By contrast:

~~~python
shared = iter(values)
alias = shared

assert next(shared) == 10
assert next(alias) == 20  # same iterator object
assert alias is shared
~~~

A useful type-level distinction is `collections.abc.Iterable[T]` versus `collections.abc.Iterator[T]`. The former promises that `iter()` can produce an iterator; the latter also promises `__next__()`. These abstract base classes are useful for documenting APIs, although structural protocol behavior and registration details mean that an `isinstance` check is not a universal proof of every possible iteration behavior.

## 15. Exhaustion, StopIteration, and generator return values

An iterator normally remains exhausted after it raises `StopIteration`. Calling `next()` again does not restart it.

~~~python
iterator = iter([7])
assert next(iterator) == 7

for _ in range(2):
    try:
        next(iterator)
    except StopIteration:
        pass
    else:
        raise AssertionError("iterator should remain exhausted")
~~~

A generator can also finish with `return`. That ends the generator and raises `StopIteration`; a return value becomes the exception's `value` attribute for a caller that manually drives the generator.

~~~python
def collect_count():
    yield "record"
    return 42


generator = collect_count()
assert next(generator) == "record"

try:
    next(generator)
except StopIteration as finished:
    assert finished.value == 42
~~~

A normal `for` loop consumes the termination signal and does not expose this return value. Delegating with `yield from` can capture it, which is covered in the next section.

**PEP 479:** if a `StopIteration` exception accidentally escapes from inside a generator's body, Python transforms it into a `RuntimeError`. This prevents an internal bug from being mistaken for the generator's normal completion signal. Use `return` to finish a generator intentionally; do not manually raise `StopIteration` from generator code.

## 16. yield from: delegation and composition

`yield from iterable` delegates production to a sub-iterator. It is more than a compact loop: it forwards the generator protocol to the delegated iterator and retrieves the subgenerator's return value when delegation finishes.

~~~python
def child():
    yield "child: one"
    yield "child: two"
    return "child complete"


def parent():
    result = yield from child()
    yield f"parent received: {result}"


assert list(parent()) == [
    "child: one",
    "child: two",
    "parent received: child complete",
]
~~~

Line by line:

1. Calling `parent()` creates its generator object.
2. Advancing it reaches `yield from child()`.
3. The parent delegates iteration to the child generator.
4. Each child yield is delivered to the caller of the parent.
5. When the child returns, its return value is captured in `result`.
6. The parent resumes and yields its own final message.

This is useful for composing parsers, recursive tree traversals, and pipelines from smaller generators. For a simple iterable where no return value or protocol delegation is needed, a normal `for` loop may be clearer.

## 17. The generator lifecycle: next, send, throw, and close

A generator is a resumable computation with a small public lifecycle:

~~~text
created
   |
   | next() or send(None)
   v
running ── yield value ──► suspended
   ^                         |
   |------ next/send/throw ---|
   |
   +---- return / exception ----► exhausted

suspended -- close() --> GeneratorExit is raised inside generator
                              |
                              +--> finally cleanup, then exhausted
~~~

- `next(g)` resumes and makes the suspended `yield` expression evaluate to `None`.
- `g.send(value)` resumes and makes that expression evaluate to `value`.
- `g.throw(error)` resumes by raising the supplied exception at the suspension point.
- `g.close()` injects `GeneratorExit`, allowing `finally` blocks to run.

A non-`None` value cannot be sent before the generator has started. Start it with `next(g)` or `g.send(None)`.

~~~python
def dialogue():
    try:
        answer = yield "question"
        yield f"answer: {answer}"
    finally:
        print("cleanup")


conversation = dialogue()
assert next(conversation) == "question"
assert conversation.send("yes") == "answer: yes"
conversation.close()
~~~

The `finally` block is the right place for generator-local cleanup. A generator should not swallow `GeneratorExit` and continue yielding; doing so violates the close protocol and causes an error.

**Exception injection:** `throw()` is useful when a consumer needs to signal a suspended generator. The generator can catch that exception at the `yield` expression, recover, or let it propagate. Prefer ordinary function calls and explicit state when that makes control flow easier to understand; `send` and `throw` are powerful but make a protocol more complex.

## 18. Resource-owning generators and deterministic cleanup

A suspended generator can retain references to open files, sockets, database cursors, and other resources. The generator's local variables and execution state remain available while it is suspended. That is useful for streaming, but it means resource lifetime must be designed explicitly.

~~~python
def read_records(path):
    with open(path, encoding="utf-8") as source:
        for line in source:
            yield line.rstrip("\\n")
~~~

The `with` statement ensures that when the generator finishes or is closed, the file context exits. If a consumer stops early, close the generator explicitly when deterministic cleanup matters:

~~~python
records = read_records("records.txt")
try:
    first = next(records)
finally:
    records.close()
~~~

For a public API where the consumer should control the resource lifetime, a context manager can make the contract more visible. Do not depend on CPython reference counting or prompt garbage collection to close an external resource. Python implementations may differ in when unreachable objects are finalized.

## 19. Generator expressions, comprehensions, and one-shot consumption

A generator expression is lazy:

~~~python
squares = (number * number for number in range(5))
~~~

A list comprehension is eager:

~~~python
squares_list = [number * number for number in range(5)]
~~~

Choose based on the required behavior:

| Requirement | Better fit |
|---|---|
| Process each result once | Generator expression |
| Need length, indexing, or repeated traversal | List |
| Need a stable snapshot of changing input | List |
| Need to validate all results immediately | Often a list or explicit loop |
| Very large or unbounded stream | Generator / iterator |

A generator is generally one-shot. Once consumed, it does not replay its values. If multiple independent consumers need the same data, decide whether to materialize it, reopen/re-query the source, or explicitly duplicate the stream.

`itertools.tee(iterator, n)` creates n logical iterators, but it may need to buffer values that one consumer has advanced past while another has not. It is not a free way to create multiple independent copies of an infinite stream. If consumers advance at very different rates, memory use can grow with the distance between them.

## 20. Useful tools from itertools

The `itertools` module provides efficient building blocks for iterator pipelines. A few examples:

~~~python
from itertools import chain, islice, takewhile

combined = chain([1, 2], (3, 4))
first_three = list(islice(combined, 3))
assert first_three == [1, 2, 3]

below_four = list(takewhile(lambda value: value < 4, [1, 2, 3, 4, 1]))
assert below_four == [1, 2, 3]
~~~

- `chain` treats multiple iterables as one sequential stream.
- `islice` takes a bounded portion without building the whole source.
- `takewhile` stops at the first item that fails its predicate; it does not skip that item and continue searching.

Other useful tools include `count`, `cycle`, `repeat`, `zip_longest`, `groupby`, and `accumulate`. Read each function's consumption behavior carefully. For example, `groupby` groups adjacent equal keys, not all equal keys throughout an arbitrary input; sort first if global grouping is required.

## 21. Asynchronous iteration: async for and async generators

Synchronous iteration obtains the next value immediately through `next()`. Asynchronous iteration allows obtaining the next value to require an awaitable operation, such as waiting for a network message.

The asynchronous protocol uses `__aiter__()` and `__anext__()`; exhaustion is signaled by `StopAsyncIteration`. An asynchronous generator uses `async def` with `yield`.

~~~python
async def message_stream(messages):
    for message in messages:
        yield message


async def collect_messages():
    collected = []
    async for message in message_stream(["connected", "received", "closed"]):
        collected.append(message)
    return collected
~~~

Run asynchronous code inside an event loop, for example with `asyncio.run(collect_messages())`. An async generator does not automatically make CPU-heavy work parallel. It provides suspension points where the event loop can run other tasks while this task waits.

Use asynchronous iteration for naturally asynchronous sources such as sockets, streaming HTTP responses, and asynchronous database cursors. Use ordinary iteration for in-memory synchronous data; adding `async` without actual asynchronous waiting adds complexity rather than speed.

## 22. Performance and design trade-offs

For n values, consuming the full iterator is O(n) time. A generator typically retains O(1) traversal state per stage, but that does not mean the whole application always uses O(1) memory:

- The source may itself be a large in-memory list.
- The consumer may accumulate every output in another list.
- `tee` may buffer values for lagging consumers.
- A generator may retain large local objects across a suspension.
- A pipeline stage may perform expensive work between yields.

A generator can reduce peak memory by avoiding intermediate collections. It can also add per-item Python execution overhead compared with some optimized bulk operations. Measure representative workloads with profiling tools before choosing based on speed. Prefer generators for streaming and bounded memory; prefer materialized collections when repeated access, indexing, or a stable snapshot is needed.

## 23. Debugging checklist

When an iterator pipeline behaves unexpectedly, ask:

1. Is the object an iterable, an iterator, or both?
2. Has some earlier code already consumed the iterator?
3. Are two variables aliases for the same iterator object?
4. Is the consumer accidentally calling `list()` on a huge or unbounded source?
5. Is the generator suspended while retaining a resource or large local object?
6. Is an exception being raised at a yield point or while advancing the source?
7. Does the pipeline rely on adjacent grouping, ordering, or a single-pass property?
8. Should early termination explicitly call `close()` or use a context manager?

A practical debugging technique is to inspect one step at a time with `next()`, but remember that doing so consumes the iterator. For non-destructive inspection, use a reproducible source or create a fresh iterator where possible.

## 24. Extended labs, interview prompts, flashcards, and challenge

**Labs**
1. Implement a custom iterator that reads fixed-size chunks from a binary file.
2. Write a generator that flattens one level of nested iterables using `yield from`.
3. Create a generator that validates records and yields either valid records or structured errors.
4. Use `islice` to inspect a bounded prefix of a very large source.
5. Compare a generator pipeline with a list pipeline using `tracemalloc` on representative input; record the methodology rather than assuming one is always faster.
6. Implement an asynchronous generator and consume it with `async for`.

**Interview prompts**
- Explain the difference between iterable, iterator, and generator.
- What does `for` do conceptually when it receives an iterable?
- Why does a generator retain local variables across yields?
- What does `yield from` delegate, and how can it retrieve a return value?
- What is PEP 479 protecting against?
- Why can `itertools.tee` consume substantial memory?
- How do synchronous and asynchronous iterator protocols differ?
- Why should resource cleanup not depend on garbage collection timing?

**Flashcards**
- Q: Which exception ends a synchronous iterator? A: `StopIteration`.
- Q: Which exception ends an asynchronous iterator? A: `StopAsyncIteration`.
- Q: What does a generator's `send(value)` do? A: Resumes it and supplies the value returned by the suspended yield expression.
- Q: What does `close()` inject? A: `GeneratorExit`.
- Q: What does `yield from` do? A: Delegates iteration and generator protocol operations to a sub-iterator.
- Q: Does `tee` duplicate all data immediately? A: No; it buffers values as needed when consumers get out of step.

**Mini quiz**
1. Why can two calls to `iter(a_list)` advance independently?
2. What happens if a non-`None` value is sent before a generator starts?
3. Why is `return` preferable to manually raising `StopIteration` inside a generator?
4. When can a generator expression use more memory than expected?
5. Why is an async generator useful for a network stream but not automatically faster for CPU-bound calculations?

**Challenge — resilient streaming ETL:** build a pipeline that reads newline-delimited JSON incrementally, validates each record, yields valid records, sends malformed-record details to a separate error stream, and closes the input deterministically when the consumer stops early. Add tests for empty input, malformed JSON, early termination, and a source that raises an I/O exception.

**Official references**
- [Iterator types](https://docs.python.org/3/library/stdtypes.html#iterator-types)
- [Iterator protocol and abstract base classes](https://docs.python.org/3/library/collections.abc.html#collections.abc.Iterator)
- [Yield expressions and generator methods](https://docs.python.org/3/reference/expressions.html#yield-expressions)
- [PEP 479 — StopIteration handling inside generators](https://peps.python.org/pep-0479/)
- [itertools](https://docs.python.org/3/library/itertools.html)
- [Asynchronous iterator and generator expressions](https://docs.python.org/3/reference/expressions.html#asynchronous-generator-functions)
