from pathlib import Path
from unittest.mock import AsyncMock, patch

from library_engine.config import Settings
from library_engine.processor import LibraryProcessor


async def test_process_batch_with_mocked_catalog(
    test_settings: Settings,
    sample_records: list[dict[str, object]],
    tmp_path: Path,
) -> None:
    mock_fetch = AsyncMock(return_value={"publisher": "MockPress", "genre": "Tech"})
    output_file = tmp_path / "report.jsonl"

    with patch("library_engine.processor.fetch_book_metadata", mock_fetch):
        processor = LibraryProcessor(settings=test_settings)
        summary = await processor.process_batch(sample_records, output_file)

    assert summary["total_valid"] == 2
    assert summary["total_rejected"] == 1
    assert summary["unique_users"] == 1
    assert summary["movements_by_type"] == {"loan": 1, "return": 1}
    assert output_file.exists()
    assert len(output_file.read_text(encoding="utf-8").splitlines()) == 2
