import pytest

from library_engine.config import Settings


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        max_concurrency=2,
        log_level="DEBUG",
        catalog_api_timeout=0.5,
        max_loan_days=14,
    )


@pytest.fixture
def sample_records() -> list[dict[str, object]]:
    return [
        {
            "type": "loan",
            "isbn": "9780134685991",
            "title": "Effective Java",
            "user_id": "U-1",
            "timestamp": "2026-11-28T10:00:00",
            "days": 7,
        },
        {
            "type": "return",
            "isbn": "9780134685991",
            "title": "Effective Java",
            "user_id": "U-1",
            "timestamp": "2026-11-30T10:00:00",
        },
        {
            "type": "loan",
            "isbn": "9781492056355",
            "title": "Fluent Python",
            "user_id": "U-2",
            "timestamp": "2026-11-29T08:00:00",
            "days": 30,
        },
    ]
