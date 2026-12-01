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

## 13. Line-by-line worked lab: a lazy transformation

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


## 14. Worked execution trace: generator suspension and resumption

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
