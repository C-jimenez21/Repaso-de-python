import asyncio
import logging
from pathlib import Path

from library_engine.config import Settings
from library_engine.exceptions import LibraryError
from library_engine.io_utils import batch_iterator, stream_jsonl_records
from library_engine.processor import LibraryProcessor


async def run_pipeline(
    input_path: Path, output_path: Path, settings: Settings | None = None
) -> None:
    settings = settings or Settings()
    processor = LibraryProcessor(settings=settings)
    for idx, batch in enumerate(
        batch_iterator(stream_jsonl_records(input_path), batch_size=3), start=1
    ):
        batch_output = output_path.parent / f"report_batch_{idx}.jsonl"
        summary = await processor.process_batch(batch, batch_output)
        print(f"Lote {idx} -> {summary}")


def main() -> None:
    settings = Settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    root = Path(__file__).resolve().parents[2]
    input_file = root / "data" / "sample_movements.jsonl"
    output_file = root / "output" / "report.jsonl"
    try:
        asyncio.run(run_pipeline(input_file, output_file, settings))
    except LibraryError as exc:
        logging.getLogger(__name__).error("Error de dominio: %s", exc)


if __name__ == "__main__":
    main()
