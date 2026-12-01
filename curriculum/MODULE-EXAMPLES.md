# Topic-Specific Worked Examples

Run each example in Python 3.11+. Predict the output first, then explain every binding, operation, and side effect. These examples complement the shared name-binding illustration in each module.

## 01 — Fundamentals: identity and mutability

    first = [1, 2]
    second = first
    second.append(3)
    print(first, first is second)

first creates a list; second binds to the same object; append mutates it; is checks identity. Output: [1, 2, 3] True.

## 02 — Control flow: iterator loop

    scores = [72, 91, 84]
    for index, score in enumerate(scores, start=1):
        if score >= 90:
            print(index, "excellent")
        else:
            print(index, "keep practising")

enumerate yields index/value pairs. Each iteration binds both targets and evaluates the branch.

## 03 — Functions: safe optional list

    def add_tag(tag, tags=None):
        if tags is None:
            tags = []
        tags.append(tag)
        return tags

None is a sentinel. A new list is created per call, avoiding a shared mutable default.

## 04 — Modules: entry-point guard

    def main():
        print("Run the application")

    if __name__ == "__main__":
        main()

When executed as a script, __name__ is "__main__". When imported, main is not called automatically.

## 05 — OOP: instance state

    class Counter:
        def __init__(self):
            self.value = 0
        def increment(self):
            self.value += 1

    counter = Counter()
    counter.increment()
    print(counter.value)

Counter creates an instance; self refers to it. += reads, adds, and rebinds the attribute.

## 06 — Files: managed text stream

    from pathlib import Path
    path = Path("notes.txt")
    path.write_text("hello\n", encoding="utf-8")
    with path.open(encoding="utf-8") as stream:
        print(stream.readline().strip())

Path represents a filesystem path. with guarantees the stream is closed on block exit.

## 07 — Exceptions: preserve cause

    def parse_age(raw):
        try:
            return int(raw)
        except ValueError as exc:
            raise ValueError("age must be an integer") from exc

int converts text or raises ValueError. The handler catches only that expected error; from preserves the original cause.

## 08 — Generators: lazy values

    def squares(limit):
        for number in range(limit):
            yield number * number
    values = squares(3)
    print(next(values), next(values), next(values))

Calling squares creates a generator without running its body. next resumes it to each yield. Output: 0 1 4.

## 09 — Decorators: wrapper

    from functools import wraps
    def announce(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            print("calling", function.__name__)
            return function(*args, **kwargs)
        return wrapper
    @announce
    def greet(name):
        return f"Hello, {name}"

The decorator receives greet and returns wrapper. wraps preserves useful metadata. The decorated name refers to wrapper.

## 10 — Context managers: cleanup

    from contextlib import contextmanager
    @contextmanager
    def managed():
        print("acquire")
        try:
            yield "resource"
        finally:
            print("release")
    with managed() as resource:
        print(resource)

Code before yield is enter behavior; code after yield is exit behavior. finally runs even when the body raises.

## 11 — Type hints: protocol

    from typing import Protocol
    class Reader(Protocol):
        def read(self, size: int = -1) -> str: ...
    def first_line(reader: Reader) -> str:
        return reader.read().splitlines()[0]

Protocol describes required behavior, not a concrete parent. Static analysis checks compatibility; Python does not enforce the annotation automatically.

## 12 — Testing: parametrization

    import pytest
    @pytest.mark.parametrize(
        ("value", "expected"),
        [(0, False), (1, True), (2, True), (3, False)],
    )
    def test_is_prime_small_values(value, expected):
        assert is_prime(value) is expected

Parametrize runs one test body for multiple cases. assert reports failures; is checks boolean identity.

## 13 — Algorithms: binary search

    def binary_search(values, target):
        low, high = 0, len(values) - 1
        while low <= high:
            middle = (low + high) // 2
            if values[middle] == target:
                return middle
            if values[middle] < target:
                low = middle + 1
            else:
                high = middle - 1
        return -1

Input must be sorted. Each iteration halves the interval: O(log n) time, O(1) auxiliary space.

## 14 — Concurrency: async overlap

    import asyncio
    async def fetch_label(label):
        await asyncio.sleep(0.1)
        return label
    async def main():
        results = await asyncio.gather(
            fetch_label("A"), fetch_label("B")
        )
        print(results)
    asyncio.run(main())

await suspends the current task so the event loop can run another task. This overlaps I/O waits, not CPU-bound Python execution.

## 15 — Networking: explicit timeout

    import requests
    response = requests.get("https://example.com", timeout=(3.05, 10))
    response.raise_for_status()
    print(response.status_code)

The tuple sets connect and read timeouts. raise_for_status raises for unsuccessful status codes. Declare requests as a dependency and handle network exceptions.

## 16 — Databases: parameterized SQL

    import sqlite3
    with sqlite3.connect("app.db") as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS item (id INTEGER PRIMARY KEY, name TEXT)"
        )
        connection.execute(
            "INSERT INTO item(name) VALUES (?)", ("keyboard",)
        )

The placeholder binds data separately from SQL syntax. The connection context commits on success and rolls back on exception.

## 17 — Web: request schema

    from pydantic import BaseModel
    class CreateTask(BaseModel):
        title: str
        completed: bool = False

Pydantic validates input while constructing the model. The default applies when completed is omitted. Frameworks use schemas at request boundaries.

## 18 — Data analysis: vectorization

    import pandas as pd
    frame = pd.DataFrame({"price": [10, 20, 30], "quantity": [2, 1, 4]})
    frame["total"] = frame["price"] * frame["quantity"]
    print(frame["total"].sum())

Series multiplication is element-wise and index-aligned. sum aggregates without a Python loop over rows.

## 19 — Visualization: axes

    import matplotlib.pyplot as plt
    days = ["Mon", "Tue", "Wed"]
    visitors = [120, 150, 135]
    figure, axes = plt.subplots()
    axes.plot(days, visitors, marker="o")
    axes.set(title="Visitors", xlabel="Day", ylabel="People")
    figure.tight_layout()
    plt.show()

The figure owns axes; axes owns the plotted line and labels. Units and labels make the chart interpretable.

## 20 — ML: split before fitting

    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = make_pipeline(StandardScaler(), LogisticRegression())
    model.fit(X_train, y_train)
    print(model.score(X_test, y_test))

The pipeline fits scaling on training data during fit, preventing test leakage. Choose metrics that match class balance and error costs.

## 21 — Patterns: Strategy

    class MemberDiscount:
        def apply(self, total):
            return total * 0.9
    def checkout(total, strategy):
        return strategy.apply(total)
    print(checkout(100, MemberDiscount()))

checkout depends on a behavior contract, not a specific discount rule. New strategies can be added without rewriting checkout.

## 22 — Performance: measure

    from timeit import timeit
    def build_with_append(size):
        result = []
        for value in range(size):
            result.append(value)
        return result
    print(timeit(lambda: build_with_append(10_000), number=100))

timeit repeats the callable and reports elapsed seconds. Compare equivalent workloads and record runtime version and input size.

## 23 — CPython: bytecode

    import dis
    def add(left, right):
        return left + right
    dis.dis(add)

disassembles the function code object. Opcode details vary by CPython release and are not language guarantees.

## 24 — Architecture: repository boundary

    class InMemoryTasks:
        def __init__(self):
            self.items = []
        def save(self, task):
            self.items.append(task)
    class TaskService:
        def __init__(self, repository):
            self.repository = repository
        def create(self, task):
            self.repository.save(task)

TaskService depends on a small behavior contract. A database adapter can replace the in-memory adapter without changing the use case.

## 25 — Production: environment configuration

    import os
    def load_port():
        raw = os.environ.get("PORT", "8000")
        port = int(raw)
        if not 1 <= port <= 65535:
            raise ValueError("PORT must be between 1 and 65535")
        return port

Environment values are strings and require parsing and validation. Never commit secrets; use a secret manager in deployed environments.

---

Add tests, deliberately trigger failure cases, and explain object references and execution flow. Some examples require the named third-party package.
