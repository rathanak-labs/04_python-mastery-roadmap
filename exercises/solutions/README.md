# Verified Reference Solutions

This directory contains worked solutions for selected progressive exercises.
Solutions are designed to be imported and tested rather than tied directly to
interactive terminal input.

## Beginner set

See beginner.py for reference implementations of all six tasks in the
Beginner Practice Set.

| Exercise | Public API | Contract and important edge cases |
|---|---|---|
| Temperature converter | convert_temperature(value, from_unit, to_unit) | Supports C/F in either direction; rejects non-finite values and unknown units |
| FizzBuzz | fizz_buzz(limit=100) | Includes 1 through limit; zero returns an empty list; negative limits are rejected |
| Word/character counter | count_words_and_characters(text) | Words use whitespace splitting; character count includes spaces and newlines |
| Guessing game | play_guessing_game(secret_number, guesses, max_attempts=10) | Consumes no more than the attempt limit; returns win status and attempts used |
| Contact book | ContactBook | Case-insensitive names; duplicate additions rejected; missing lookup returns None |
| JSON settings | load_json_settings(path, defaults) | Missing file returns defaults; file values override defaults; malformed JSON and non-object roots fail visibly |

## Run the tests

From the repository root:

```bash
python -m pytest tests/test_beginner_solutions.py
```

Or run the test module with the standard library:

```bash
python -m unittest tests.test_beginner_solutions
```

## Complexity notes

- Temperature conversion: O(1) time and O(1) auxiliary space.
- Word counting: O(n) time; split() creates a list of words, so auxiliary space is O(w), where w is the number of words.
- FizzBuzz: O(limit) time and O(limit) output space.
- Guessing game: O(min(g, a)) time, where g is the available guesses and a is the attempt limit; O(1) auxiliary space.
- Contact book: average O(1) lookup/insert/delete by normalized key; storage is O(c) for c contacts.
- JSON settings: O(b) time and O(k) output space for b input bytes and k resulting keys; parsing materializes the JSON document in memory.

The complexity statements describe expected built-in dictionary behavior under
ordinary hashing assumptions. They are not wall-clock guarantees.

## Design notes

- Core behavior is separated from prompts and terminal I/O, making tests deterministic.
- Validation is explicit at public boundaries; Python annotations alone do not enforce input types.
- Missing configuration is treated differently from malformed configuration. Only FileNotFoundError selects defaults; invalid JSON and unrelated I/O errors propagate.
- The guessing-game evaluator consumes an iterable lazily and stops at the configured attempt limit.
