from pathlib import Path
from unittest.mock import AsyncMock, patch

from library_engine.main import run_pipeline


async def test_run_pipeline_processes_jsonl_and_writes_batches(tmp_path: Path) -> None:
    input_file = tmp_path / "input.jsonl"
    input_file.write_text(
        '{"type": "loan", "isbn": "9780134685991", "title": "Effective Java", '
        '"user_id": "U-1", "timestamp": "2026-11-28T10:00:00", "days": 5}\n'
        '{"type": "return", "isbn": "9781492056355", "title": "Fluent Python", '
        '"user_id": "U-2", "timestamp": "2026-11-29T10:00:00", "condition": "good"}\n',
        encoding="utf-8",
    )
    output_file = tmp_path / "out" / "report.jsonl"

    with patch(
        "library_engine.processor.fetch_book_metadata",
        AsyncMock(return_value={"publisher": "TestPub", "genre": "Code"}),
    ):
        await run_pipeline(input_file, output_file)

    batch_report = tmp_path / "out" / "report_batch_1.jsonl"
    assert batch_report.exists()
    assert len(batch_report.read_text(encoding="utf-8").splitlines()) == 2
