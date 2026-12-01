# ruff: noqa: I001
"""Check relative Markdown links in repository documentation."""

import pathlib
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = pathlib.Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?(?:\[[^\]]*\])\((?:<([^>]+)>|([^)]*))\)")


class MarkdownLinkTests(unittest.TestCase):
    def test_relative_markdown_targets_exist(self) -> None:
        missing: list[str] = []

        for source in ROOT.rglob("*.md"):
            if ".git" in source.parts:
                continue
            markdown = source.read_text(encoding="utf-8")
            for match in LINK.finditer(markdown):
                destination = (match.group(1) or match.group(2) or "").strip()
                if not destination:
                    continue
                destination = destination.split(maxsplit=1)[0]
                parsed = urlsplit(destination)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue

                target_path = unquote(parsed.path)
                if target_path.startswith("/"):
                    target = ROOT / target_path.lstrip("/")
                else:
                    target = source.parent / target_path

                if not target.exists():
                    missing.append(f"{source.relative_to(ROOT)} -> {destination}")

        self.assertEqual(
            missing,
            [],
            "Broken relative Markdown links:\n" + "\n".join(missing),
        )


if __name__ == "__main__":
    unittest.main()
