import asyncio
import logging
import time
from pathlib import Path
from typing import Any

from library_engine.decorators import async_ttl_cache, measure_time
from library_engine.exceptions import ExternalCatalogTimeoutError, LibraryError
from library_engine.io_utils import report_session
from library_engine.models import LibraryMovement

logger = logging.getLogger(__name__)


@async_ttl_cache
async def fetch_book_metadata(isbn: str) -> dict[str, Any]:
    """Simula consulta a un servicio externo de editorial/catálogo."""
    await asyncio.sleep(0.05)  # Simulación de latencia de red
    catalog_db: dict[str, dict[str, str]] = {
        "9780134685991": {"publisher": "Addison-Wesley", "genre": "Software"},
        "9781492056355": {"publisher": "O'Reilly", "genre": "Python"},
    }
    return catalog_db.get(isbn, {"publisher": "Desconocida", "genre": "General"})


class LibraryProcessor:
    def __init__(
        self,
        max_concurrency: int = 5,
        catalog_api_timeout: float = 1.5,
        max_loan_days: int = 14,
    ) -> None:
        self.max_concurrency = max_concurrency
        self.catalog_api_timeout = catalog_api_timeout
        self.max_loan_days = max_loan_days
        self.semaphore = asyncio.Semaphore(max_concurrency)

    async def enrich_movement(
        self, movement: LibraryMovement
    ) -> tuple[LibraryMovement, float]:
        async with self.semaphore:
            start = time.perf_counter()
            try:
                meta = await asyncio.wait_for(
                    fetch_book_metadata(movement.isbn),
                    timeout=self.catalog_api_timeout,
                )
            except TimeoutError as exc:
                raise ExternalCatalogTimeoutError(
                    f"Timeout consultando ISBN {movement.isbn}"
                ) from exc
            movement.metadata = meta
            latency_ms = (time.perf_counter() - start) * 1000
            return movement, latency_ms

    @measure_time
    def parse_raw_records(
        self, raw_records: list[dict[str, Any]]
    ) -> tuple[list[LibraryMovement], int]:
        valid: list[LibraryMovement] = []
        rejected = 0
        for raw in raw_records:
            try:
                mov = LibraryMovement.from_raw_dict(
                    raw, max_loan_days=self.max_loan_days
                )
                valid.append(mov)
            except LibraryError as exc:
                rejected += 1
                logger.warning("Registro rechazado: %s", exc)
        return sorted(valid), rejected

    async def process_batch(
        self, raw_records: list[dict[str, Any]], output_report: Path
    ) -> dict[str, Any]:
        movements, rejected = self.parse_raw_records(raw_records)
        tasks = [self.enrich_movement(mov) for mov in movements]
        enriched_results = await asyncio.gather(*tasks)

        processed_movs = [mov for mov, _ in enriched_results]
        latencies = [lat for _, lat in enriched_results]

        # Comprensiones de conjuntos, listas y diccionarios para métricas
        unique_users = {mov.user_id for mov in processed_movs}
        unique_isbns = {mov.isbn for mov in processed_movs}
        by_type = {
            mov_type: sum(1 for m in processed_movs if m.movement_type() == mov_type)
            for mov_type in {m.movement_type() for m in processed_movs}
        }

        summary: dict[str, Any] = {
            "total_valid": len(processed_movs),
            "total_rejected": rejected,
            "unique_users": len(unique_users),
            "unique_isbns": len(unique_isbns),
            "movements_by_type": by_type,
            "avg_latency_ms": (
                round(sum(latencies) / len(latencies), 2) if latencies else 0.0
            ),
        }

        with report_session(output_report) as f:
            for mov in processed_movs:
                f.write(mov.to_json() + "\n")

        return summary
