"""Reference implementations for the six beginner exercises.

The functions are independent of terminal input/output so they can be tested
deterministically. A CLI can call these functions at its edges.
"""
from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import islice
from pathlib import Path


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a finite temperature between Celsius and Fahrenheit."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("temperature must be a number")
    if not math.isfinite(value):
        raise ValueError("temperature must be finite")

    if not isinstance(from_unit, str) or not isinstance(to_unit, str):
        raise TypeError("units must be strings")
    source = from_unit.strip().upper()
    target = to_unit.strip().upper()
    if source not in {"C", "F"} or target not in {"C", "F"}:
        raise ValueError("units must be 'C' or 'F'")

    if source == target:
        return float(value)
    if source == "C":
        return (value * 9 / 5) + 32
    return (value - 32) * 5 / 9


def fizz_buzz(limit: int = 100) -> list[str]:
    """Return FizzBuzz labels for integers from 1 through limit."""
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")
    if limit < 0:
        raise ValueError("limit cannot be negative")

    results: list[str] = []
    for number in range(1, limit + 1):
        if number % 15 == 0:
            results.append("FizzBuzz")
        elif number % 3 == 0:
            results.append("Fizz")
        elif number % 5 == 0:
            results.append("Buzz")
        else:
            results.append(str(number))
    return results


def count_words_and_characters(text: str) -> tuple[int, int]:
    """Return (word_count, character_count); characters include whitespace."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return len(text.split()), len(text)


@dataclass(frozen=True)
class GuessOutcome:
    """Observable result of a bounded guessing-game attempt sequence."""

    won: bool
    attempts_used: int


def play_guessing_game(
    secret_number: int,
    guesses: Iterable[int],
    max_attempts: int = 10,
) -> GuessOutcome:
    """Evaluate at most max_attempts guesses without interactive input."""
    if isinstance(secret_number, bool) or not isinstance(secret_number, int):
        raise TypeError("secret_number must be an integer")
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
        raise TypeError("max_attempts must be an integer")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    attempts_used = 0
    for guess in islice(guesses, max_attempts):
        if isinstance(guess, bool) or not isinstance(guess, int):
            raise TypeError("each guess must be an integer")
        attempts_used += 1
        if guess == secret_number:
            return GuessOutcome(won=True, attempts_used=attempts_used)

    return GuessOutcome(won=False, attempts_used=attempts_used)


class ContactBook:
    """Small in-memory contact book with case-insensitive name lookup."""

    def __init__(self) -> None:
        self._contacts: dict[str, tuple[str, str]] = {}

    def add(self, name: str, phone: str) -> None:
        normalized_name = self._normalize_name(name)
        if not isinstance(phone, str) or not phone.strip():
            raise ValueError("phone must be a non-empty string")
        if normalized_name in self._contacts:
            raise ValueError(f"contact already exists: {name.strip()}")
        self._contacts[normalized_name] = (name.strip(), phone.strip())

    def get(self, name: str) -> str | None:
        """Return a phone number, or None when the contact does not exist."""
        normalized_name = self._normalize_name(name)
        contact = self._contacts.get(normalized_name)
        return None if contact is None else contact[1]

    def remove(self, name: str) -> bool:
        """Remove a contact and return whether one existed."""
        normalized_name = self._normalize_name(name)
        return self._contacts.pop(normalized_name, None) is not None

    @staticmethod
    def _normalize_name(name: str) -> str:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-empty string")
        return name.strip().casefold()


def load_json_settings(
    path: str | Path,
    defaults: Mapping[str, object],
) -> dict[str, object]:
    """Load a JSON object, overlay it on defaults, or use defaults if absent.

    Malformed JSON, a non-object JSON root, and other I/O errors propagate so
    callers can distinguish missing configuration from invalid configuration.
    """
    if not isinstance(defaults, Mapping):
        raise TypeError("defaults must be a mapping")

    settings = dict(defaults)
    try:
        with Path(path).open("r", encoding="utf-8") as file:
            loaded = json.load(file)
    except FileNotFoundError:
        return settings

    if not isinstance(loaded, dict):
        raise ValueError("settings JSON root must be an object")

    settings.update(loaded)
    return settings
