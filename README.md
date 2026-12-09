# Library Engine

Motor asíncrono de ingesta y procesamiento de movimientos de librería. El proyecto
recorre los contenidos del taller **Python Avanzado para Datos e IA aplicada**:
POO avanzada, decoradores, generadores, context managers, errores, concurrencia,
tooling, testing y CI.

## Estado

- Python 3.12+
- 12 tests y una cobertura cercana al 88%
- `ruff`, `mypy --strict` y `pytest` en verde
- CI con GitHub Actions

## Requisitos

- Python 3.12 o superior
- [Poetry](https://python-poetry.org/) 2.x

## Instalación

```bash
pipx install poetry   # solo si aún no tienes Poetry
poetry install
```

`poetry install` crea el entorno virtual e instala las dependencias principales
junto con el grupo `dev` (pytest, mypy y ruff).

## Configuración

Copia `.env.example` a `.env` y ajusta los valores:

| Variable | Por defecto | Descripción |
| --- | --- | --- |
| `MAX_CONCURRENCY` | `5` | Número máximo de consultas simultáneas |
| `LOG_LEVEL` | `INFO` | Nivel de logging |
| `CATALOG_API_TIMEOUT` | `1.5` | Timeout en segundos para el catálogo |
| `MAX_LOAN_DAYS` | `14` | Días máximos de préstamo |

`Settings` carga el archivo automáticamente con `python-dotenv`.

## Uso

```bash
poetry run python -m library_engine.main
```

El pipeline lee `data/sample_movements.jsonl`, procesa en lotes de 3 y escribe
`output/report_batch_N.jsonl`. El directorio `output/` está ignorado por Git.

## Estructura

```text
.
├── data/
│   └── sample_movements.jsonl
├── src/library_engine/
│   ├── __init__.py
│   ├── config.py          # Settings y variables de entorno
│   ├── decorators.py      # measure_time y async_ttl_cache
│   ├── exceptions.py      # jerarquía de errores de dominio
│   ├── io_utils.py        # streaming JSONL, lotes y context manager
│   ├── main.py            # entrypoint del pipeline
│   ├── models.py          # POO de movimientos y serialización
│   └── processor.py       # concurrencia, métricas y reporte
├── tests/
│   ├── conftest.py
│   ├── test_io_utils.py
│   ├── test_main.py
│   ├── test_models.py
│   └── test_processor.py
├── .github/workflows/ci.yml
├── .env.example
├── poetry.lock
└── pyproject.toml
```

## Arquitectura del pipeline

1. `stream_jsonl_records` lee el archivo línea a línea mediante un generador.
2. `batch_iterator` agrupa los registros con `itertools.batched`.
3. `LibraryMovement.from_raw_dict` valida y construye `LoanMovement` o
   `ReturnMovement`.
4. `LibraryProcessor` enriquece cada movimiento con `asyncio.gather`, un semáforo
   y `asyncio.wait_for`.
5. `report_session` escribe el JSONL y mide la duración de la sesión.
6. Las comprensiones calculan usuarios, ISBN y tipos de movimiento.

## Calidad

```bash
poetry run ruff check src tests
poetry run mypy src
poetry run pytest --cov=library_engine --cov-report=term-missing --cov-fail-under=80
```

El workflow `.github/workflows/ci.yml` ejecuta las tres comprobaciones en cada
push a `main` y en cada pull request.

## Mapa de clases

| Clase | Tema | Commits | Tag |
| --- | --- | --- | --- |
| Preparación | Estructura inicial, `.gitignore` y pyproject mínimo | `5917f77` | — |
| 1 | POO avanzada, mixins, properties, dunders y type hints | `10393a2`, `896487e` | `clase-1` |
| 2 | Decoradores, generadores, iteradores y context managers | `196a4e0`, `6849a6e`, `7af9fc9` | `clase-2` |
| 3 | Excepciones, logging, asyncio y comprensiones | `9ffafb2`, `6a2dbe9`, `26c5fa2` | `clase-3` |
| 4 | Entornos virtuales, estructura, dependencias y dotenv | `eab87d1`, `4aca34c` | `clase-4` |
| 5 | pytest, mocking, cobertura y CI | `dc8dbd9`, `444b4c0`, `da4dc1c`, `1812c0f` | `clase-5` |

El commit de documentación cierra el recorrido con el tag `v0.1.0`.

Para inspeccionar el recorrido:

```bash
git log --oneline --decorate --graph
git show clase-1
```
