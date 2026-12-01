# Chapter 12 — Testing

**Level:** Intermediate · **Prerequisites:** Chapters 01–11 · **Python:** 3.11+

## Learning outcomes
Design tests around observable behavior, distinguish unit/integration/system tests, use unittest and pytest, manage fixtures and parametrization, isolate external dependencies, and interpret coverage responsibly.

## 1. Why tests exist
Tests are executable checks of expected behavior. They provide fast feedback, document contracts, prevent regressions, and make refactoring safer. A passing test suite does not prove a program is correct; it provides evidence for the cases and properties actually tested.

## 2. Arrange, Act, Assert
A clear test usually has three parts:
- **Arrange:** construct the input and dependencies.
- **Act:** call the behavior under test.
- **Assert:** compare the result with the expected outcome.

~~~python
def apply_discount(price: float, rate: float) -> float:
    if price < 0 or not 0 <= rate <= 1:
        raise ValueError("invalid price or rate")
    return price * (1 - rate)

def test_apply_discount():
    result = apply_discount(100, 0.2)
    assert result == 80
~~~

The test names the behavior and checks the public result. Avoid testing private implementation details unless there is a compelling reason.

## 3. Test boundaries and failures
A useful suite checks ordinary values, boundaries, empty inputs, and invalid inputs:

~~~python
import pytest

@pytest.mark.parametrize(
    ("price", "rate", "expected"),
    [(100, 0, 100), (100, 0.2, 80), (0, 0.5, 0)],
)
def test_valid_discount(price, rate, expected):
    assert apply_discount(price, rate) == expected

def test_invalid_rate():
    with pytest.raises(ValueError):
        apply_discount(100, 1.5)
~~~

Parametrization runs the same behavioral rule across multiple data sets. This reduces copy/paste and makes boundary coverage visible.

## 4. Fixtures and cleanup
A fixture creates reusable test setup and can manage cleanup:

~~~python
import pytest

@pytest.fixture
def sample_users():
    return [{"name": "Ada"}, {"name": "Grace"}]

def test_user_count(sample_users):
    assert len(sample_users) == 2
~~~

Fixtures can have function, class, module, package, or session scope. Wider scope reduces repeated setup but shares state across more tests; choose scope deliberately. Prefer function scope for mutable test data unless sharing is specifically intended.

## 5. Unit, integration, and end-to-end tests
- **Unit test:** exercises a small unit in isolation, often with dependencies replaced.
- **Integration test:** verifies multiple components work together, such as a service and a real temporary database.
- **End-to-end test:** exercises a user-visible workflow across the system.

A healthy suite has many fast focused tests and a smaller number of broader integration/end-to-end tests. The exact ratio depends on the system.

## 6. Mocks and fakes
A fake is a lightweight working implementation, such as an in-memory repository. A mock records interactions and can assert that a call occurred. Use them to isolate slow or unreliable boundaries, not to mock every internal function. Excessive mocking can make tests pass while the real components fail to integrate.

## 7. What test isolation means
Tests should not depend on execution order, external network availability, local machine state, or data left by earlier tests. Use temporary directories, in-memory databases where suitable, deterministic clocks/random seeds, and cleanup fixtures. If a test touches a real external service, label it and manage credentials and environment explicitly.

## 8. Common mistakes
- Testing only happy paths.
- Tests that rely on order or shared mutable state.
- Mocking implementation details instead of external boundaries.
- Flaky tests that sleep and hope for timing.
- Huge tests with many unrelated assertions.
- Treating line coverage as proof of correctness.
- Catching all exceptions in the application just to make a test pass.

## 9. Coverage, property tests, and mutation thinking
Coverage reports which code ran, not whether assertions were meaningful. Property-based testing generates many inputs to test general invariants, such as sorting output is ordered and contains the same elements as the input. Mutation testing deliberately changes code to see whether tests detect the defect. These techniques complement example-based tests.

## 10. Best practices and performance
Keep tests deterministic and fast. Give each test one clear behavioral reason to fail. Prefer public contracts and realistic boundary data. Run linting, type checks, and tests in CI. Profile slow tests and avoid unnecessary global setup. A unit test should usually not depend on a live network or production database.

Use unittest when you want a built-in framework and xUnit-style classes. Use pytest for concise tests, fixtures, parametrization, and a broad plugin ecosystem. Do not add a testing framework without a team or project need.

## 11. Language comparison
- **C:** tests often use frameworks such as CTest or Unity; test doubles are frequently explicit.
- **Java:** JUnit has a familiar test-case and fixture model.
- **JavaScript:** Jest/Vitest provide test runners and mocks; asynchronous test behavior must be awaited.
- **PHP:** PHPUnit offers unit and integration test facilities.

## 12. Practice lab
1. Write tests for a pure calculation function.
2. Add parameterized normal, empty, and boundary cases.
3. Test an expected exception.
4. Use tmp_path to test file handling without leaving artifacts.
5. Replace a repository dependency with an in-memory fake, then add one integration test with SQLite.

**Challenge:** establish a test suite for the inventory capstone. Include domain unit tests, database integration tests, API tests, and one end-to-end workflow. Explain what each test layer protects.

## Interview check
- Unit versus integration versus end-to-end?
- What makes a test deterministic?
- Fixture scope trade-offs?
- Mock versus fake?
- Why is coverage not correctness?

## Further reading
- [unittest](https://docs.python.org/3/library/unittest.html)
- [pytest documentation](https://docs.pytest.org/en/stable/)
- [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 13. Line-by-line worked lab: parametrized tests and an exception assertion

~~~python
import pytest

@pytest.mark.parametrize(
    ("raw", "expected"),
    [("3", 3), ("0", 0), ("-2", -2)],
)
def test_parse_int(raw, expected):
    assert int(raw) == expected

def test_bad_integer():
    with pytest.raises(ValueError):
        int("three")
~~~

1. Import pytest.
2. The parametrize decorator supplies multiple argument sets to one test function.
3. Each tuple provides raw input and expected result.
4. pytest runs the test once for each parameter pair.
5. assert checks the observed value against the expected value.
6. raises is a context manager that passes only when the expected exception occurs.
7. If int("three") did not raise ValueError, the test would fail.

Tests should target your application function, not merely Python's built-in int; this compact example isolates the testing mechanics.
## Study checkpoint

**Key takeaways**
- Tests are executable evidence for specific behaviors, not a proof of correctness.
- Arrange/Act/Assert keeps tests focused.
- Isolation and deterministic setup prevent flaky, order-dependent suites.

**Flashcards**
- Q: What is a fixture? A: Reusable setup and cleanup for tests.
- Q: Mock versus fake? A: A mock records interactions; a fake is a lightweight working implementation.
- Q: What does coverage measure? A: Which code ran, not whether assertions were meaningful.

**Mini quiz**
1. Which test layer would verify SQL integration?
2. Why is a sleep-based test flaky?
3. How can excessive mocking create false confidence?


## 14. Worked execution trace: isolate file-based tests with tmp_path

~~~python
from pathlib import Path


def save_message(path: Path, message: str) -> None:
    path.write_text(message, encoding="utf-8")


def test_save_message(tmp_path):
    target = tmp_path / "message.txt"

    save_message(target, "hello")

    assert target.read_text(encoding="utf-8") == "hello"
~~~

**Why this test is reliable:** pytest provides a unique temporary directory through the `tmp_path` fixture. The test writes only inside that directory, so it does not depend on a developer's working files and does not leave a permanent artifact in the repository.

**Line-by-line**
1. Import `Path` so the function accepts a path object rather than manually concatenating strings.
2. `save_message` receives the destination and content as explicit inputs.
3. `write_text` writes UTF-8 text and closes the file.
4. pytest injects the `tmp_path` fixture into the test function.
5. The `/` operator builds a child path using platform-aware path rules.
6. The test performs the action.
7. The assertion reads the result and checks the observable contract.

**Isolation model**

~~~text
pytest test invocation
   |
   +-- unique tmp_path
          |
          +-- message.txt
~~~

The fixture's temporary directory is managed by pytest. Each test gets an isolated location, which helps prevent order-dependent file collisions.

**Extension:** test an empty message, Unicode text, and a path whose parent directory does not exist. Decide whether the production function should create parent directories or require the caller to do so. That decision belongs in the function contract.

**Testing principle:** test your own behavior, not Python's `Path.write_text` implementation. Add failure-path tests only for failures your function promises to handle.
