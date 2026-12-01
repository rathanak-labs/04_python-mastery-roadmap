from pathlib import Path


def test_curriculum_contains_25_modules():
    root = Path(__file__).resolve().parents[1]
    modules = sorted((root / "curriculum").glob("[0-9][0-9]-*/README.md"))
    assert len(modules) == 25


def test_root_docs_exist():
    root = Path(__file__).resolve().parents[1]
    assert all((root / name).is_file() for name in ("README.md", "ROADMAP.md", "PROGRESS.md"))
