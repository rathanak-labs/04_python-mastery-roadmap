from __future__ import annotations

from collections.abc import Iterator

import pytest

from exercises.solutions.easy import (
    BatchIterator,
    DataFormatError,
    RecordValidationError,
    iter_json_lines,
    load_json_records,
    parse_csv_records,
    select_records_by_status,
)


def test_load_json_records_parses_objects_and_empty_array() -> None:
    assert load_json_records('[{"id": 1}, {"id": 2}]') == [{"id": 1}, {"id": 2}]
    assert load_json_records("[]") == []


def test_load_json_records_distinguishes_invalid_json_and_wrong_shapes() -> None:
    with pytest.raises(DataFormatError) as error:
        load_json_records("{")
    assert isinstance(error.value.__cause__, ValueError)

    with pytest.raises(RecordValidationError) as error:
        load_json_records('{"id": 1}')
    assert error.value.record_number == 1

    with pytest.raises(RecordValidationError) as error:
        load_json_records('[{"id": 1}, null]')
    assert error.value.record_number == 2


def test_parse_csv_records_preserves_strings_and_handles_empty_input() -> None:
    assert parse_csv_records("name,score\nAda,42\nLinus,7\n") == [
        {"name": "Ada", "score": "42"},
        {"name": "Linus", "score": "7"},
    ]
    assert parse_csv_records("") == []
    assert parse_csv_records("  \n") == []
    assert parse_csv_records("name,score\n") == []


def test_parse_csv_records_rejects_bad_headers_and_row_width() -> None:
    with pytest.raises(DataFormatError):
        parse_csv_records("name,name\nAda,Ada\n")
    with pytest.raises(DataFormatError):
        parse_csv_records(",score\nAda,42\n")
    with pytest.raises(RecordValidationError) as error:
        parse_csv_records("name,score\nAda\n")
    assert error.value.record_number == 2


def test_select_records_by_status_does_not_mutate_inputs() -> None:
    original = [{"status": "active", "name": "A"}, {"status": "inactive", "name": "B"}]
    selected = select_records_by_status(original, "active")
    assert selected == [{"status": "active", "name": "A"}]
    assert selected[0] is not original[0]
    assert len(original) == 2


def test_iter_json_lines_is_lazy_and_skips_blank_lines() -> None:
    consumed: list[int] = []

    def source() -> Iterator[str]:
        for number, line in enumerate(('{"id": 1}', "", '{"id": 2}'), start=1):
            consumed.append(number)
            yield line

    records = iter_json_lines(source())
    assert consumed == []
    assert next(records) == {"id": 1}
    assert consumed == [1]
    assert list(records) == [{"id": 2}]
    assert consumed == [1, 2, 3]


def test_iter_json_lines_reports_malformed_or_non_object_lines() -> None:
    with pytest.raises(DataFormatError, match="line 2"):
        list(iter_json_lines(['{"id": 1}', "{"]))
    with pytest.raises(RecordValidationError) as error:
        list(iter_json_lines(["", "[]"]))
    assert error.value.record_number == 2


def test_batch_iterator_obeys_iterator_protocol_and_does_not_read_ahead() -> None:
    consumed: list[int] = []

    def source() -> Iterator[int]:
        for number in range(5):
            consumed.append(number)
            yield number

    batches = BatchIterator(source(), 2)
    assert iter(batches) is batches
    assert next(batches) == [0, 1]
    assert consumed == [0, 1]
    assert next(batches) == [2, 3]
    assert consumed == [0, 1, 2, 3]
    assert next(batches) == [4]
    with pytest.raises(StopIteration):
        next(batches)


def test_batch_iterator_validates_batch_size() -> None:
    with pytest.raises(TypeError):
        BatchIterator([1], True)
    with pytest.raises(ValueError):
        BatchIterator([1], 0)


def test_cli_main_reads_file_and_prints_record_count(tmp_path, capsys) -> None:
    from exercises.solutions.easy import main

    json_file = tmp_path / "records.json"
    json_file.write_text('[{"id": 1}, {"id": 2}]', encoding="utf-8")
    assert main(["--format", "json", str(json_file)]) == 0
    assert capsys.readouterr().out == '{"record_count": 2}\n'

    csv_file = tmp_path / "records.csv"
    csv_file.write_text("id\n1\n2\n3\n", encoding="utf-8")
    assert main(["--format", "csv", str(csv_file)]) == 0
    assert capsys.readouterr().out == '{"record_count": 3}\n'
