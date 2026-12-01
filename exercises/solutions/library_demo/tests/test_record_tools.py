import json

from record_tools import count_names
from record_tools.cli import main


def test_count_names_normalizes_and_ignores_blank_values() -> None:
    assert count_names([" Ada ", "ADA", "", "Grace"]) == {"ada": 2, "grace": 1}


def test_cli_prints_json_summary(tmp_path, capsys) -> None:
    source = tmp_path / "names.txt"
    source.write_text("Ada\nGrace\nada\n", encoding="utf-8")
    assert main([str(source)]) == 0
    assert json.loads(capsys.readouterr().out) == {"ada": 2, "grace": 1}
