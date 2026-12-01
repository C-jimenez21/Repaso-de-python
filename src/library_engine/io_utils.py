import itertools
import json
import logging
from collections.abc import Generator, Iterator
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def stream_jsonl_records(filepath: Path) -> Generator[dict[str, Any], None, None]:
    """Lee un archivo JSONL línea por línea sin cargarlo completo en memoria."""
    with filepath.open("r", encoding="utf-8") as file:
        for line_num, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                logger.warning("Línea %d corrupta ignorada: %s", line_num, exc)
                raise ValueError(f"JSON inválido en línea {line_num}") from exc


def batch_iterator(
    iterable: Iterator[Any], batch_size: int
) -> Generator[list[Any], None, None]:
    """Agrupa elementos de un iterador en lotes usando itertools.batched."""
    for batch in itertools.batched(iterable, batch_size):
        yield list(batch)
