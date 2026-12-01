from __future__ import annotations

from collections.abc import Iterator

import pytest

from exercises.solutions.intermediate import (
    CsvImportError,
    InMemoryUserRepository,
    PairwiseIterator,
    User,
    UserAlreadyExistsError,
    UserNotFoundError,
    UserService,
    bfs_shortest_path,
    binary_search,
    import_customer_csv,
    iter_normalized_words,
    iter_word_counts,
    retry,
    temporary_config,
    top_k_frequent,
)


def test_csv_import_keeps_valid_rows_and_reports_each_invalid_row() -> None:
    source = (
        "age,email,name\n"
        "36,ada@example.com,Ada\n"
        "not-a-number,grace@example.com,Grace\n"
        "20,invalid-email,Linus\n"
        "22,ken@example.com,Ken,extra\n"
        "-1,negative@example.com,Negative\n"
        "25,alan@example.com,Alan\n"
    )
    result = import_customer_csv(source)
    assert [(row.name, row.age) for row in result.records] == [("Ada", 36), ("Alan", 25)]
    assert [issue.line_number for issue in result.issues] == [3, 4, 5, 6]
    assert "integer" in result.issues[0].message


def test_csv_import_validates_headers_and_malformed_csv() -> None:
    with pytest.raises(CsvImportError, match="header"):
        import_customer_csv("name,name,age\nAda,ada@example.com,36\n")
    with pytest.raises(CsvImportError, match="empty"):
        import_customer_csv("")
    with pytest.raises(CsvImportError, match="malformed"):
        import_customer_csv('name,email,age\n"Ada,ada@example.com,36\n')


def test_pairwise_iterator_protocol_and_lazy_consumption() -> None:
    consumed: list[int] = []

    def source() -> Iterator[int]:
        for value in range(4):
            consumed.append(value)
            yield value

    pairs = PairwiseIterator(source())
    assert iter(pairs) is pairs
    assert next(pairs) == (0, 1)
    assert consumed == [0, 1]
    assert next(pairs) == (1, 2)
    assert consumed == [0, 1, 2]
    assert next(pairs) == (2, 3)
    with pytest.raises(StopIteration):
        next(pairs)


def test_generator_pipeline_normalizes_then_counts_words() -> None:
    lines = ["Python is fun", "", "PYTHON is powerful"]
    assert list(iter_normalized_words(lines)) == [
        "python", "is", "fun", "python", "is", "powerful"
    ]
    counts = iter_word_counts(iter_normalized_words(lines))
    assert list(counts) == [("python", 2), ("is", 2), ("fun", 1), ("powerful", 1)]


def test_retry_preserves_metadata_and_retries_only_selected_errors() -> None:
    calls = 0

    @retry(max_attempts=3, exceptions=(OSError,))
    def sometimes_fails(value: int) -> int:
        """Return a value after transient failures."""
        nonlocal calls
        calls += 1
        if calls < 3:
            raise OSError("temporary")
        return value * 2

    assert sometimes_fails(5) == 10
    assert calls == 3
    assert sometimes_fails.__name__ == "sometimes_fails"
    assert sometimes_fails.__doc__ == "Return a value after transient failures."

    @retry(max_attempts=4, exceptions=(OSError,))
    def wrong_error() -> None:
        raise ValueError("not retryable")

    with pytest.raises(ValueError, match="not retryable"):
        wrong_error()


def test_retry_exhaustion_reraises_last_exception_and_validates_options() -> None:
    calls = 0

    @retry(max_attempts=2, exceptions=(OSError,))
    def always_fails() -> None:
        nonlocal calls
        calls += 1
        raise OSError("still down")

    with pytest.raises(OSError, match="still down"):
        always_fails()
    assert calls == 2
    with pytest.raises(ValueError):
        retry(max_attempts=0)
    with pytest.raises(TypeError):
        retry(max_attempts=True)


def test_temporary_config_restores_existing_and_missing_keys_after_error() -> None:
    config: dict[str, object] = {"mode": "safe", "retries": 2}
    with pytest.raises(RuntimeError):
        with temporary_config(config, {"mode": "fast", "new": True}) as active:
            assert active == {"mode": "fast", "retries": 2, "new": True}
            raise RuntimeError("failure inside context")
    assert config == {"mode": "safe", "retries": 2}


def test_typed_service_uses_repository_protocol_and_domain_errors() -> None:
    repository = InMemoryUserRepository()
    service = UserService(repository)
    user = User("u-1", "Ada")
    service.register_user(user)
    assert service.get_user("u-1") == user
    with pytest.raises(UserAlreadyExistsError):
        service.register_user(user)
    with pytest.raises(UserNotFoundError):
        service.get_user("missing")


def test_binary_search_handles_boundaries_duplicates_and_missing_values() -> None:
    assert binary_search([], 1) is None
    assert binary_search([7], 7) == 0
    assert binary_search([1, 3, 5, 7, 9], 1) == 0
    assert binary_search([1, 3, 5, 7, 9], 9) == 4
    assert binary_search([1, 3, 5, 7, 9], 4) is None
    assert binary_search([2, 2, 2], 2) in {0, 1, 2}


def test_bfs_returns_shortest_path_and_handles_cycles_and_unreachable_nodes() -> None:
    graph = {
        "A": ["B", "C"],
        "B": ["A", "D"],
        "C": ["D", "E"],
        "D": ["B", "C", "F"],
        "E": [],
        "F": [],
    }
    assert bfs_shortest_path(graph, "A", "F") == ["A", "B", "D", "F"]
    assert bfs_shortest_path(graph, "A", "A") == ["A"]
    assert bfs_shortest_path(graph, "F", "Z") is None


def test_top_k_frequency_is_stable_for_ties_and_validates_k() -> None:
    assert top_k_frequent(["b", "a", "b", "c", "a", "d"], 2) == [
        ("b", 2),
        ("a", 2),
    ]
    assert top_k_frequent([1, 1, 2], 0) == []
    assert top_k_frequent([1, 1, 2], 10) == [(1, 2), (2, 1)]
    with pytest.raises(ValueError):
        top_k_frequent([1], -1)
    with pytest.raises(TypeError):
        top_k_frequent([1], True)
