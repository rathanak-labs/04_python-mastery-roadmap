"""Syntax-check Python examples embedded in the textbook Markdown."""

import ast
import re
import unittest
from collections.abc import Iterator
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "textbook" / "chapters"
OPENING_FENCE = re.compile(r"^\s*(?P<fence>`{3,}|~{3,})(?P<info>.*)$")


def python_code_blocks(path: Path) -> Iterator[tuple[int, str]]:
    """Yield (starting line, source) for fenced blocks labeled Python."""
    active_fence: str | None = None
    active_language = ""
    block_start = 0
    source_lines: list[str] = []

    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if active_fence is None:
            match = OPENING_FENCE.match(line)
            if match is None:
                continue
            info = match.group("info").strip()
            language = info.split(maxsplit=1)[0] if info else ""
            active_fence = match.group("fence")
            active_language = language
            block_start = line_number + 1
            source_lines = []
            continue

        stripped = line.strip()
        closing_pattern = rf"{re.escape(active_fence[0])}{{{len(active_fence)},}}\s*"
        if re.fullmatch(closing_pattern, stripped):
            if active_language == "python":
                yield block_start, "\n".join(source_lines)
            active_fence = None
            active_language = ""
            source_lines = []
            continue

        source_lines.append(line)

    if active_fence is not None:
        raise AssertionError(f"{path}: unclosed Markdown fence starting at line {block_start - 1}")


class MarkdownPythonSyntaxTests(unittest.TestCase):
    def test_all_python_code_fences_parse(self) -> None:
        chapter_paths = sorted(CHAPTERS.glob("*.md"))
        self.assertEqual(len(chapter_paths), 25, "expected all 25 textbook chapters")

        checked_blocks = 0
        syntax_errors: list[str] = []

        for path in chapter_paths:
            for block_number, (start_line, source) in enumerate(
                python_code_blocks(path), start=1
            ):
                checked_blocks += 1
                try:
                    ast.parse(source, filename=f"{path.name}:block-{block_number}")
                except SyntaxError as error:
                    syntax_errors.append(
                        f"{path.name}:{start_line}: block {block_number}: {error.msg}"
                    )

        self.assertGreater(checked_blocks, 0, "no Python code fences were discovered")
        self.assertEqual(
            syntax_errors,
            [],
            "Python code fences must be syntactically valid:\n" + "\n".join(syntax_errors),
        )


if __name__ == "__main__":
    unittest.main()
