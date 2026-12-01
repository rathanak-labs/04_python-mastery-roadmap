# ruff: noqa: I001
import json
import tempfile
import unittest
from pathlib import Path

from exercises.solutions.beginner import (
    ContactBook,
    GuessOutcome,
    convert_temperature,
    count_words_and_characters,
    fizz_buzz,
    load_json_settings,
    play_guessing_game,
)


class BeginnerSolutionTests(unittest.TestCase):
    def test_temperature_conversion_and_validation(self) -> None:
        self.assertAlmostEqual(convert_temperature(0, "C", "F"), 32)
        self.assertAlmostEqual(convert_temperature(32, "F", "C"), 0)
        self.assertEqual(convert_temperature(10, "c", "C"), 10.0)
        with self.assertRaises(ValueError):
            convert_temperature(10, "K", "C")
        with self.assertRaises(ValueError):
            convert_temperature(float("inf"), "C", "F")
        with self.assertRaises(TypeError):
            convert_temperature(True, "C", "F")

    def test_fizz_buzz(self) -> None:
        self.assertEqual(
            fizz_buzz(15),
            [
                "1", "2", "Fizz", "4", "Buzz",
                "Fizz", "7", "8", "Fizz", "Buzz",
                "11", "Fizz", "13", "14", "FizzBuzz",
            ],
        )
        self.assertEqual(fizz_buzz(0), [])
        with self.assertRaises(ValueError):
            fizz_buzz(-1)
        with self.assertRaises(TypeError):
            fizz_buzz(True)

    def test_word_and_character_counts(self) -> None:
        self.assertEqual(count_words_and_characters("  Python is fun\n"), (3, 16))
        self.assertEqual(count_words_and_characters(""), (0, 0))
        with self.assertRaises(TypeError):
            count_words_and_characters(123)  # type: ignore[arg-type]

    def test_guessing_game_is_bounded(self) -> None:
        self.assertEqual(
            play_guessing_game(7, [1, 7, 9], max_attempts=3),
            GuessOutcome(won=True, attempts_used=2),
        )
        self.assertEqual(
            play_guessing_game(7, [1, 2, 3, 7], max_attempts=3),
            GuessOutcome(won=False, attempts_used=3),
        )
        self.assertEqual(
            play_guessing_game(7, [], max_attempts=3),
            GuessOutcome(won=False, attempts_used=0),
        )
        with self.assertRaises(ValueError):
            play_guessing_game(7, [], max_attempts=0)

        consumed: list[int] = []

        def guesses():
            for value in [1, 2, 3, 4]:
                consumed.append(value)
                yield value

        outcome = play_guessing_game(99, guesses(), max_attempts=2)
        self.assertEqual(outcome.attempts_used, 2)
        self.assertEqual(consumed, [1, 2])

    def test_contact_book(self) -> None:
        contacts = ContactBook()
        contacts.add(" Ada ", " 555-0100 ")
        self.assertEqual(contacts.get("ADA"), "555-0100")
        self.assertIsNone(contacts.get("Grace"))
        with self.assertRaises(ValueError):
            contacts.add("ada", "555-0101")
        self.assertTrue(contacts.remove("Ada"))
        self.assertFalse(contacts.remove("Ada"))

    def test_json_settings_defaults_merge_and_errors(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            settings_path = Path(directory) / "settings.json"
            defaults = {"theme": "light", "retries": 3}

            self.assertEqual(load_json_settings(settings_path, defaults), defaults)

            settings_path.write_text(
                json.dumps({"theme": "dark"}),
                encoding="utf-8",
            )
            self.assertEqual(
                load_json_settings(settings_path, defaults),
                {"theme": "dark", "retries": 3},
            )

            settings_path.write_text("[1, 2]", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json_settings(settings_path, defaults)

            settings_path.write_text("{invalid", encoding="utf-8")
            with self.assertRaises(json.JSONDecodeError):
                load_json_settings(settings_path, defaults)


if __name__ == "__main__":
    unittest.main()
