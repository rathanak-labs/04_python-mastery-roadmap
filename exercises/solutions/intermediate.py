"""Reference solutions for the Level 3 intermediate practice set."""
from __future__ import annotations

import csv
import io
import re
from collections import Counter, deque
from collections.abc import Callable, Iterable, Iterator, Mapping, MutableMapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from functools import wraps
from typing import ParamSpec, Protocol, TypeVar


class CsvImportError(ValueError):
    """Raised when a CSV document has invalid structure."""

@dataclass(frozen=True)
class CsvIssue:
    line_number: int
    message: str

@dataclass(frozen=True)
class CustomerRecord:
    name: str
    email: str
    age: int

@dataclass(frozen=True)
class CsvImportResult:
    records: tuple[CustomerRecord, ...]
    issues: tuple[CsvIssue, ...]

def import_customer_csv(source: str) -> CsvImportResult:
    """Import name,email,age CSV rows, retaining valid rows and reporting bad ones."""
    reader = csv.reader(io.StringIO(source, newline=""), strict=True)
    try:
        headers = next(reader)
    except StopIteration:
        raise CsvImportError("CSV document is empty") from None
    except csv.Error as exc:
        raise CsvImportError("CSV document is malformed") from exc
    normalized = [header.strip().lower() for header in headers]
    required = {"name", "email", "age"}
    if len(normalized) != len(set(normalized)) or set(normalized) != required:
        raise CsvImportError("header must contain unique name, email, and age columns")
    records: list[CustomerRecord] = []
    issues: list[CsvIssue] = []
    try:
        for row in reader:
            line_number = reader.line_num
            if not row:
                continue
            if len(row) != len(normalized):
                issues.append(CsvIssue(line_number, f"expected 3 fields, received {len(row)}"))
                continue
            values = dict(zip(normalized, (value.strip() for value in row), strict=True))
            name, email, age_text = values["name"], values["email"], values["age"]
            if not name:
                issues.append(CsvIssue(line_number, "name must not be empty"))
                continue
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                issues.append(CsvIssue(line_number, "email must be a basic address"))
                continue
            try:
                age = int(age_text)
            except ValueError:
                issues.append(CsvIssue(line_number, "age must be an integer"))
                continue
            if age < 0:
                issues.append(CsvIssue(line_number, "age must not be negative"))
                continue
            records.append(CustomerRecord(name=name, email=email, age=age))
    except csv.Error as exc:
        raise CsvImportError("CSV document is malformed") from exc
    return CsvImportResult(tuple(records), tuple(issues))

T = TypeVar("T")

class PairwiseIterator(Iterator[tuple[T, T]]):
    """Yield adjacent pairs from an iterable, retaining only one prior item."""
    def __init__(self, items: Iterable[T]) -> None:
        self._items = iter(items)
        self._previous: T | None = None
        self._started = False

    def __iter__(self) -> PairwiseIterator[T]:
        return self

    def __next__(self) -> tuple[T, T]:
        if not self._started:
            self._previous = next(self._items)
            self._started = True
        current = next(self._items)
        previous = self._previous
        self._previous = current
        return previous, current  # type: ignore[return-value]

def iter_normalized_words(lines: Iterable[str]) -> Iterator[str]:
    """Yield lowercase words from non-empty lines, one word at a time."""
    for line in lines:
        for word in line.split():
            yield word.casefold()

def iter_word_counts(words: Iterable[str]) -> Iterator[tuple[str, int]]:
    """Consume words and yield final counts in first-seen order."""
    counts: Counter[str] = Counter()
    for word in words:
        counts[word] += 1
    yield from counts.items()

P = ParamSpec("P")
R = TypeVar("R")

def retry(
    *,
    max_attempts: int = 3,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry selected exceptions; attempts include the first call."""
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
        raise TypeError("max_attempts must be an integer")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if not isinstance(exceptions, tuple) or not exceptions or not all(
        isinstance(exception, type) and issubclass(exception, Exception)
        for exception in exceptions
    ):
        raise TypeError("exceptions must be a non-empty tuple of Exception types")

    def decorate(function: Callable[P, R]) -> Callable[P, R]:
        @wraps(function)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, max_attempts + 1):
                try:
                    return function(*args, **kwargs)
                except exceptions:
                    if attempt == max_attempts:
                        raise
            raise AssertionError("unreachable retry state")
        return wrapped
    return decorate

@contextmanager
def temporary_config(
    target: MutableMapping[str, object],
    updates: Mapping[str, object],
) -> Iterator[MutableMapping[str, object]]:
    """Apply temporary mapping values and restore prior state, even on errors."""
    missing = object()
    previous = {key: target.get(key, missing) for key in updates}
    try:
        target.update(updates)
        yield target
    finally:
        for key, value in previous.items():
            if value is missing:
                target.pop(key, None)
            else:
                target[key] = value

@dataclass(frozen=True)
class User:
    user_id: str
    name: str

class UserRepository(Protocol):
    """Persistence contract required by UserService."""
    def get_by_id(self, user_id: str) -> User | None: ...
    def save(self, user: User) -> None: ...

class UserNotFoundError(LookupError):
    """Raised when a requested user does not exist."""

class UserAlreadyExistsError(ValueError):
    """Raised when attempting to register an existing user ID."""

class UserService:
    """Business operations expressed against a repository protocol."""
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def get_user(self, user_id: str) -> User:
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    def register_user(self, user: User) -> None:
        if self._repository.get_by_id(user.user_id) is not None:
            raise UserAlreadyExistsError(user.user_id)
        self._repository.save(user)

class InMemoryUserRepository:
    """Dictionary-backed repository for examples and unit tests."""
    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def get_by_id(self, user_id: str) -> User | None:
        return self._users.get(user_id)

    def save(self, user: User) -> None:
        self._users[user.user_id] = user

def binary_search(items: Sequence[int], target: int) -> int | None:
    """Return an index containing target in a sorted sequence, or None."""
    left, right = 0, len(items) - 1
    while left <= right:
        middle = (left + right) // 2
        value = items[middle]
        if value == target:
            return middle
        if value < target:
            left = middle + 1
        else:
            right = middle - 1
    return None

Node = TypeVar("Node")

def bfs_shortest_path(
    graph: Mapping[Node, Iterable[Node]],
    start: Node,
    goal: Node,
) -> list[Node] | None:
    """Return a shortest unweighted path, or None when goal is unreachable."""
    if start == goal:
        return [start]
    queue: deque[Node] = deque([start])
    parents: dict[Node, Node | None] = {start: None}
    while queue:
        current = queue.popleft()
        for neighbor in graph.get(current, ()):
            if neighbor in parents:
                continue
            parents[neighbor] = current
            if neighbor == goal:
                path: list[Node] = [goal]
                cursor: Node | None = current
                while cursor is not None:
                    path.append(cursor)
                    cursor = parents[cursor]
                path.reverse()
                return path
            queue.append(neighbor)
    return None

def top_k_frequent(items: Iterable[T], k: int) -> list[tuple[T, int]]:
    """Return up to k values by frequency; ties follow first-seen order."""
    if isinstance(k, bool) or not isinstance(k, int):
        raise TypeError("k must be an integer")
    if k < 0:
        raise ValueError("k must not be negative")
    counts: Counter[T] = Counter(items)
    return sorted(counts.items(), key=lambda item: item[1], reverse=True)[:k]
