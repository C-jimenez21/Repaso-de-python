import itertools
import json
import logging
import time
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TextIO

from library_engine.exceptions import InvalidBookDataError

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
                raise InvalidBookDataError(
                    f"JSON inválido en línea {line_num}"
                ) from exc


def batch_iterator(
    iterable: Iterator[Any], batch_size: int
) -> Generator[list[Any], None, None]:
    """Agrupa elementos de un iterador en lotes usando itertools.batched."""
    for batch in itertools.batched(iterable, batch_size):
        yield list(batch)


@contextmanager
def report_session(output_path: Path) -> Generator[TextIO, None, None]:
    """Context manager que gestiona el archivo de salida y registra tiempos de sesión."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    logger.info("Iniciando sesión de reporte en %s", output_path)
    file = output_path.open("w", encoding="utf-8")
    try:
        yield file
    finally:
        file.close()
        elapsed = time.perf_counter() - start
        logger.info("Sesión de reporte finalizada en %.3f s", elapsed)
