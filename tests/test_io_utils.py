from pathlib import Path

import pytest

from library_engine.exceptions import InvalidBookDataError
from library_engine.io_utils import batch_iterator, report_session, stream_jsonl_records


def test_stream_jsonl_records_valid_and_skips_blank_lines(tmp_path: Path) -> None:
    jsonl_file = tmp_path / "movements.jsonl"
    jsonl_file.write_text(
        '\n{"type": "loan", "isbn": "9780134685991", "days": 5}\n'
        "   \n"
        '{"type": "return", "isbn": "9781492056355", "condition": "good"}\n',
        encoding="utf-8",
    )

    records = list(stream_jsonl_records(jsonl_file))

    assert len(records) == 2
    assert records[0]["type"] == "loan"
    assert records[1]["type"] == "return"


def test_stream_jsonl_records_raises_on_corrupt_json(tmp_path: Path) -> None:
    jsonl_file = tmp_path / "corrupt.jsonl"
    jsonl_file.write_text("{json mal formado}\n", encoding="utf-8")

    with pytest.raises(InvalidBookDataError, match="línea 1"):
        list(stream_jsonl_records(jsonl_file))


def test_batch_iterator_groups_items_evenly_and_remainder() -> None:
    items = [1, 2, 3, 4, 5]
    batches = list(batch_iterator(iter(items), batch_size=2))

    assert batches == [[1, 2], [3, 4], [5]]


def test_report_session_creates_file_and_writes_content(tmp_path: Path) -> None:
    out_file = tmp_path / "nested" / "summary.jsonl"

    with report_session(out_file) as handle:
        handle.write('{"status": "ok"}\n')

    assert out_file.exists()
    assert out_file.read_text(encoding="utf-8") == '{"status": "ok"}\n'
