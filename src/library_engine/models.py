from __future__ import annotations

import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

from library_engine.exceptions import BookNotAvailableError, InvalidBookDataError


class JsonSerializableMixin:
    """Mixin para serializar cualquier modelo con to_dict() a JSON."""

    def to_dict(self) -> dict[str, Any]:
        raise NotImplementedError

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)


class LibraryMovement(JsonSerializableMixin, ABC):
    """Clase base abstracta para movimientos de la librería."""

    def __init__(self, isbn: str, title: str, user_id: str, timestamp: datetime) -> None:
        self.isbn = isbn
        self.title = title.strip()
        self.user_id = user_id.strip()
        self.timestamp = timestamp
        self.metadata: dict[str, Any] = {}

    @property
    def isbn(self) -> str:
        return self._isbn

    @isbn.setter
    def isbn(self, value: str) -> None:
        cleaned = value.replace("-", "").strip()
        if not self.is_valid_isbn(cleaned):
            raise InvalidBookDataError(f"ISBN inválido: {value}")
        self._isbn = cleaned

    @staticmethod
    def is_valid_isbn(isbn: str) -> bool:
        return len(isbn) in (10, 13) and isbn.isdigit()

    @classmethod
    def from_raw_dict(cls, raw: dict[str, Any], max_loan_days: int = 14) -> LibraryMovement:
        try:
            mov_type = raw["type"]
            isbn = str(raw["isbn"])
            title = str(raw["title"])
            user_id = str(raw["user_id"])
            timestamp = datetime.fromisoformat(str(raw["timestamp"]))
        except (KeyError, ValueError, TypeError) as exc:
            raise InvalidBookDataError(f"Estructura inválida en registro: {raw}") from exc

        if mov_type == "loan":
            days = int(raw.get("days", 7))
            return LoanMovement(isbn, title, user_id, timestamp, days=days, max_days=max_loan_days)
        if mov_type == "return":
            condition = str(raw.get("condition", "good"))
            return ReturnMovement(isbn, title, user_id, timestamp, condition=condition)

        raise InvalidBookDataError(f"Tipo de movimiento desconocido: {mov_type}")

    @abstractmethod
    def movement_type(self) -> str:
        ...

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.movement_type(),
            "isbn": self.isbn,
            "title": self.title,
            "user_id": self.user_id,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(isbn={self.isbn!r}, user_id={self.user_id!r}, ts={self.timestamp.isoformat()!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LibraryMovement):
            return NotImplemented
        return (self.isbn, self.user_id, self.timestamp, self.movement_type()) == (
            other.isbn,
            other.user_id,
            other.timestamp,
            other.movement_type(),
        )

    def __lt__(self, other: LibraryMovement) -> bool:
        return self.timestamp < other.timestamp


class LoanMovement(LibraryMovement):
    def __init__(
        self,
        isbn: str,
        title: str,
        user_id: str,
        timestamp: datetime,
        days: int,
        max_days: int = 14,
    ) -> None:
        super().__init__(isbn, title, user_id, timestamp)
        if days <= 0 or days > max_days:
            raise BookNotAvailableError(
                f"Préstamo solicitado por {days} días excede el máximo de {max_days}."
            )
        self.days = days

    def movement_type(self) -> str:
        return "loan"

    def to_dict(self) -> dict[str, Any]:
        base = super().to_dict()
        base["days"] = self.days
        return base


class ReturnMovement(LibraryMovement):
    def __init__(
        self,
        isbn: str,
        title: str,
        user_id: str,
        timestamp: datetime,
        condition: str = "good",
    ) -> None:
        super().__init__(isbn, title, user_id, timestamp)
        self.condition = condition

    def movement_type(self) -> str:
        return "return"

    def to_dict(self) -> dict[str, Any]:
        base = super().to_dict()
        base["condition"] = self.condition
        return base