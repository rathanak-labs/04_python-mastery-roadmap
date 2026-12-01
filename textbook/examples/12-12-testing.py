import unittest


def normalize_username(value: str) -> str:
    return value.strip().casefold()


class NormalizeUsernameTests(unittest.TestCase):
    def test_trims_and_casefolds(self):
        self.assertEqual(normalize_username("  ADA "), "ada")

    def test_empty_input(self):
        self.assertEqual(normalize_username("  "), "")





def normalize_email(value: str) -> str:
    return value.strip().casefold()


class NormalizeEmailTests(unittest.TestCase):
    def test_normalizes_whitespace_and_case(self):
        self.assertEqual(normalize_email(" ADA@EXAMPLE.COM "), "ada@example.com")

    def test_empty_value(self):
        self.assertEqual(normalize_email("  "), "")

    def test_subtests(self):
        examples = [
            (" Grace@Example.com ", "grace@example.com"),
            ("ALAN@example.com", "alan@example.com"),
        ]
        for raw, expected in examples:
            with self.subTest(raw=raw):
                self.assertEqual(normalize_email(raw), expected)


class FakeMessageSender:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def send(self, message: str) -> None:
        self.messages.append(message)


def send_welcome(sender: FakeMessageSender, name: str) -> None:
    sender.send(f"Welcome, {name}")


def test_fake_sender() -> None:
    sender = FakeMessageSender()
    send_welcome(sender, "Ada")
    assert sender.messages == ["Welcome, Ada"]


def test_mock_sender() -> None:
    from unittest.mock import Mock

    sender = Mock()
    send_welcome(sender, "Grace")
    sender.send.assert_called_once_with("Welcome, Grace")


def test_temporary_file() -> None:
    from pathlib import Path
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as directory:
        target = Path(directory) / "note.txt"
        target.write_text("hello", encoding="utf-8")
        assert target.read_text(encoding="utf-8") == "hello"


class AsyncExampleTests(unittest.IsolatedAsyncioTestCase):
    async def test_async_result(self):
        async def fetch_status() -> str:
            return "ready"

        result = await fetch_status()
        self.assertEqual(result, "ready")


if __name__ == "__main__":
    unittest.main()
