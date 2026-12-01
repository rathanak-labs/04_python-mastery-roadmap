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


## 15. unittest: test cases, assertions, and discovery

The standard-library `unittest` framework follows the xUnit family of testing tools. A test case is a class derived from `unittest.TestCase`; methods whose names begin with `test` are discovered as test methods.

~~~python
import unittest

class ArithmeticTests(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(2 + 3, 5)

    def test_invalid_operation(self):
        with self.assertRaises(ZeroDivisionError):
            1 / 0
~~~

The framework creates a fresh test-case instance for each test method. The setup/teardown hooks run around each test:

- `setUp()`: prepare state for one test.
- `tearDown()`: release per-test resources.
- `setUpClass()` / `tearDownClass()`: class-level setup and cleanup.
- `addCleanup()`: register cleanup immediately after acquiring a resource.

Prefer context managers or `addCleanup` when acquisition can fail partway through setup; cleanup should be registered as soon as the resource exists. Avoid mutable class-level state shared between test methods.

Run tests with `python -m unittest` for discovery or `python -m unittest path.to.test_module` for a specific module. Discovery conventions depend on filenames and importable package layout; keep test modules discoverable and imports stable.

## 16. pytest test discovery, assertions, and failure output

pytest discovers files such as `test_*.py` and `*_test.py`, and functions or methods named `test_*`. Plain Python `assert` statements are rewritten to provide useful failure introspection.

~~~python
def add(left: int, right: int) -> int:
    return left + right

def test_add():
    result = add(2, 3)
    assert result == 5
~~~

The assertion checks behavior, not a particular implementation. If it fails, pytest reports the compared values and source expression. Keep test modules import-safe: importing a test module should define tests and helpers, not start servers, make network requests, or mutate production data.

pytest and unittest can coexist. pytest can run many unittest.TestCase tests; choose one primary style per project where possible to reduce cognitive overhead.

## 17. Fixtures: dependency setup, teardown, and scope

A fixture is a function that supplies a dependency to a test. A fixture can use `yield` to split setup from cleanup:

~~~python
import pytest

@pytest.fixture
def temporary_config(tmp_path):
    config = tmp_path / "app.ini"
    config.write_text("[app]\nmode=test\n", encoding="utf-8")
    yield config
    config.unlink(missing_ok=True)
~~~

pytest runs the code before `yield`, provides the yielded value to the test, then runs cleanup after the test completes, including when the test fails. For a temporary file already managed by `tmp_path`, explicit unlinking is unnecessary in this particular example; it is shown to illustrate teardown syntax.

Fixture scopes:
- `function`: one fixture instance per test (default).
- `class`: shared by tests in one class.
- `module`: shared by tests in one module.
- `package`: shared within a package.
- `session`: shared for the test session.

Broader scope can reduce expensive setup, but shared mutable state introduces coupling and order sensitivity. Scope a fixture as narrowly as practical. Use `autouse=True` sparingly because implicit dependencies can make tests harder to understand.

Fixtures can depend on other fixtures. pytest resolves this dependency graph and tears fixtures down in reverse dependency order. This is useful for layered resources such as a temporary directory, database connection, and repository.

## 18. Parametrization and test matrices

Parametrization is useful when one behavioral rule must hold for many inputs. It makes the test matrix explicit:

~~~python
import pytest

@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (" Ada ", "ada"),
        ("GRACE", "grace"),
        ("", ""),
    ],
)
def test_normalize_username(raw: str, expected: str) -> None:
    assert normalize_username(raw) == expected
~~~

Each parameter row becomes a separately reported test case. Give parameters meaningful IDs for large or complicated matrices. Avoid a giant Cartesian product of every possible value: select representative boundaries and equivalence classes, and use property-based tests when exploring broad input spaces is valuable.

## 19. Mock, stub, fake, and spy

These test doubles serve different purposes:

- **Stub:** returns predetermined answers to drive a scenario.
- **Fake:** has a lightweight working implementation, such as an in-memory repository.
- **Mock:** records expected interactions and verifies that they occurred.
- **Spy:** wraps or observes a real implementation while recording calls.

Example with a mock:

~~~python
from unittest.mock import Mock

sender = Mock()
send_welcome(sender, "Ada")
sender.send.assert_called_once_with("Welcome, Ada")
~~~

Mock at architectural boundaries: email gateways, clocks, payment providers, network clients, and repositories. Avoid mocking every method on objects created inside the function under test. Over-mocking couples tests to call sequences and can let incompatible real components go unnoticed.

When patching with `unittest.mock.patch`, patch the name where the code under test looks it up, not necessarily where the original object was defined. A patch replaces a binding in a namespace; it does not globally replace every reference to the original object.

## 20. Testing exceptions, warnings, and logs

Test failure contracts deliberately:

~~~python
with pytest.raises(ValueError, match="positive"):
    calculate_pages(-1)
~~~

The context manager fails the test if the expected exception does not occur. The `match` argument checks the exception message using a regular expression. Prefer stable, meaningful parts of messages rather than brittle full-message matching unless the exact message is a public contract.

Use `pytest.warns` for expected warnings. Use `caplog` to inspect log records and levels. Avoid asserting incidental formatting or timestamps unless formatting is itself the behavior being tested.

Test that an exception is raised at the correct boundary. Catching an exception too early can turn a failure into a misleading successful result.

## 21. Temporary resources and deterministic cleanup

Use pytest's `tmp_path` and `tmp_path_factory` for file tests, and standard-library `tempfile` when writing framework-independent code. Use temporary databases or transaction rollback for persistence tests.

A resource test should verify the contract while ensuring cleanup occurs even on assertion failure. Context managers and fixture teardown are preferable to manual cleanup at the bottom of a test because failures can skip later statements.

Avoid tests that write to fixed filenames in the repository or share one temporary database file between concurrent test workers. Unique paths and per-test transactions reduce collisions.

## 22. Testing async code and concurrency

An async test must await the coroutine being tested. pytest supports async tests through an async plugin such as pytest-asyncio; unittest provides `IsolatedAsyncioTestCase` in modern Python.

~~~python
import unittest

class AsyncServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_fetch_value(self):
        result = await fetch_value()
        self.assertEqual(result, "ready")
~~~

Do not call `asyncio.run()` from inside an already-running event loop. Use the async test framework's event loop. Test cancellation, timeouts, and cleanup explicitly when they are part of the contract. Avoid arbitrary sleeps; coordinate with events, queues, barriers, or injected clocks so tests wait for conditions rather than guessed durations.

A test that passes once is not enough for concurrent code. Repeat stress-sensitive tests where useful, but keep the primary assertions deterministic and avoid depending on a particular scheduler interleaving.

## 23. Property-based testing and invariants

Example-based tests assert selected input/output pairs. Property-based testing checks general rules over many generated inputs. A sorting function, for example, should satisfy properties such as:

1. Output is ordered.
2. Output contains the same elements as input.
3. Sorting an already sorted list does not change it.
4. Sorting twice has the same result as sorting once (idempotence).

A library such as Hypothesis can generate edge cases and shrink a failing example to a smaller counterexample. Property-based testing complements, rather than eliminates, carefully selected examples. Keep invariants precise and avoid writing properties that merely restate the implementation.

## 24. Coverage and mutation testing

Line coverage tells you which executable lines ran. Branch coverage adds information about which control-flow outcomes ran. Neither tells you whether the assertions would detect a defect.

Mutation testing changes code in small ways—such as replacing `>` with `>=`—and checks whether the suite fails. A surviving mutation may indicate a missing assertion, but it may also be equivalent under the program's valid input domain. Investigate rather than treating every surviving mutation as proof of poor tests.

Use coverage to find untested areas, not as a target to maximize blindly. A high percentage can coexist with weak behavioral checks.

## 25. Test architecture, speed, and CI strategy

A useful suite often has a test pyramid shape:

~~~text
          /\
         /E2E\          few, broad, slower
        /-----\
       /Integr.\        focused component boundaries
      /---------\
     /   Unit    \      many, fast, deterministic
    /-------------\
~~~

This is a heuristic, not a mandatory numeric ratio. Place tests at the lowest layer that can meaningfully verify the behavior. Keep a smaller set of end-to-end tests for critical workflows.

A practical CI sequence:
1. Formatting and lint checks.
2. Static type checking.
3. Fast unit tests.
4. Integration tests with isolated services or containers.
5. End-to-end tests in a controlled environment.
6. Coverage or mutation analysis where justified.

Parallel test execution requires isolation: no shared mutable global state, fixed ports, or common output files. Mark tests that need external services and keep credentials out of source control.

## 26. Debugging flaky and failing tests

When a test fails:
1. Read the first failure and traceback, not just the final summary.
2. Reproduce the single test in isolation.
3. Determine whether the failure is deterministic.
4. Inspect inputs, environment, clock, random seed, filesystem, and external dependencies.
5. Reduce the case to the smallest failing behavior.
6. Fix the product defect or the test's invalid assumption; do not add sleeps or broad retries to hide uncertainty.
7. Re-run the isolated test, relevant module, and full suite.

A flaky test is a reliability defect in the feedback system. Track it, isolate the cause, and repair it rather than routinely rerunning until green.

## 27. When not to test an implementation detail

Do not assert private helper call counts, exact internal data structures, or incidental log messages when callers cannot observe them and they are not contractual. Such tests block refactoring without improving confidence.

Test an implementation detail only when it is itself a requirement: for example, a security audit may require that a sensitive operation is never invoked, or a performance contract may constrain the number of external calls. Prefer observable behavior and stable boundaries.

## 28. Extended labs, interview prompts, flashcards, quiz, and challenge

**Labs**
1. Port a small unittest suite to pytest and compare readability.
2. Build a yield fixture that opens a resource and always closes it.
3. Parametrize normal, boundary, and invalid inputs.
4. Replace a remote sender with a fake and then a mock; explain what each verifies.
5. Test a function that reads and writes files using `tmp_path`.
6. Write an async test that coordinates using `asyncio.Event`, not sleep.
7. Add property-based invariants to a collection utility.
8. Run coverage and identify a line that executes without a meaningful assertion.
9. Introduce a deliberate mutation and confirm a test detects it.

**Interview prompts**
- How does unittest create and run test cases?
- How do pytest fixtures handle setup and teardown?
- What is the difference between a stub, fake, mock, and spy?
- Why patch a name where it is looked up?
- How do you avoid race conditions in async tests?
- What does branch coverage add beyond line coverage?
- What is a useful property-based test?
- How do you diagnose a flaky test?
- What belongs in unit versus integration tests?

**Flashcards**
- Q: What is Arrange/Act/Assert? A: Setup, execute, verify.
- Q: What does a yield fixture do? A: Runs setup before yield and teardown after the test.
- Q: What is a fake? A: A lightweight working implementation of a dependency.
- Q: What does tmp_path provide? A: A unique temporary directory for a test.
- Q: Does 100% line coverage prove correctness? A: No, it does not prove assertions detect defects.
- Q: Why patch at the lookup site? A: The code under test uses the name bound in its own namespace.
- Q: Why avoid sleep in async tests? A: Timing guesses create slow and flaky tests.

**Mini quiz**
1. Why is a function-scoped fixture often the safest default?
2. How can a mock make a test pass while the real integration is broken?
3. What happens if a pytest.raises block sees no exception?
4. Why should async tests await the coroutine?
5. What does mutation testing measure that line coverage does not?
6. How can shared files break parallel tests?
7. When is it appropriate to assert an internal call count?

**Challenge — production test strategy:** create a service with a pure domain layer, a repository interface, a SQLite adapter, and an async notification gateway. Build unit tests for domain rules, integration tests for persistence, isolated tests for the gateway contract, and one end-to-end workflow. Add failure and cancellation cases, document fixture scopes, and explain what confidence each test layer provides.

**Official references**
- [unittest](https://docs.python.org/3/library/unittest.html)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [pytest documentation](https://docs.pytest.org/en/stable/)
- [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- [pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [Hypothesis](https://hypothesis.readthedocs.io/en/latest/)
- [coverage.py](https://coverage.readthedocs.io/)
