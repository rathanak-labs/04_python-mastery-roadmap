# ruff: noqa: I001
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "textbook" / "chapters"
QUIZ_BANK = ROOT / "assessments" / "quiz-bank.md"


def test_all_chapters_include_a_practice_lab_and_challenge() -> None:
    chapter_files = sorted(CHAPTERS.glob("[0-9][0-9]-*.md"))
    assert len(chapter_files) == 25

    for chapter in chapter_files:
        markdown = chapter.read_text(encoding="utf-8")
        assert re.search(r"^## \d+\. Practice lab\b", markdown, re.MULTILINE), (
            f"{chapter.name} is missing a Practice lab section"
        )
        assert re.search(r"^\*\*Challenge:\*\*", markdown, re.MULTILINE), (
            f"{chapter.name} is missing a Challenge prompt"
        )


def test_quiz_bank_has_a_reasoned_answer_for_every_question() -> None:
    markdown = QUIZ_BANK.read_text(encoding="utf-8")
    questions = re.findall(r"^\d+\. ", markdown, re.MULTILINE)
    answers = re.findall(r"^### \d+\. ", markdown, re.MULTILINE)

    assert len(questions) == 10
    assert len(answers) == len(questions)
    assert "## Answer key and reasoning" in markdown
