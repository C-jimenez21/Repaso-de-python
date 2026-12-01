import functools
import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

logger = logging.getLogger(__name__)


def measure_time(func: Callable[P, R]) -> Callable[P, R]:
    """Decorador que registra el tiempo de ejecución de funciones síncronas."""

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = (time.perf_counter() - start) * 1000
        logger.info("Función '%s' ejecutada en %.2f ms", func.__name__, elapsed)
        return result

    return wrapper


def async_ttl_cache(func: Callable[[str], Awaitable[dict[str, Any]]]) -> Callable[[str], Awaitable[dict[str, Any]]]:
    """Decorador de caché en memoria para consultas asíncronas por clave (ISBN)."""
    cache: dict[str, dict[str, Any]] = {}

    @functools.wraps(func)
    async def wrapper(isbn: str) -> dict[str, Any]:
        if isbn in cache:
            logger.debug("Cache hit para ISBN %s", isbn)
            return cache[isbn]
        result = await func(isbn)
        cache[isbn] = result
        return result

    return wrapper