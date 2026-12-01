import pytest

from library_engine.exceptions import BookNotAvailableError, InvalidBookDataError
from library_engine.models import LibraryMovement


@pytest.mark.parametrize(
    ("isbn", "expected"),
    [
        ("9780134685991", True),
        ("0134685997", True),
        ("12345", False),
        ("abcdefghij", False),
    ],
)
def test_is_valid_isbn(isbn: str, expected: bool) -> None:
    assert LibraryMovement.is_valid_isbn(isbn) is expected


def test_invalid_isbn_raises_error() -> None:
    with pytest.raises(InvalidBookDataError):
        LibraryMovement.from_raw_dict(
            {
                "type": "loan",
                "isbn": "invalid",
                "title": "Test",
                "user_id": "U-1",
                "timestamp": "2026-11-28T10:00:00",
            }
        )


def test_excess_loan_days_raises_error() -> None:
    with pytest.raises(BookNotAvailableError):
        LibraryMovement.from_raw_dict(
            {
                "type": "loan",
                "isbn": "9780134685991",
                "title": "Test",
                "user_id": "U-1",
                "timestamp": "2026-11-28T10:00:00",
                "days": 20,
            },
            max_loan_days=14,
        )
