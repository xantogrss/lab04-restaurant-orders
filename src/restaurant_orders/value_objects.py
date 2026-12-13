from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering


@total_ordering
@dataclass(frozen=True, slots=True)
class Money:
    """Незмінний об'єкт-значення для грошових сум."""

    amount: float
    currency: str = "UAH"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("Сума не може бути від'ємною.")
        if not self.currency.strip():
            raise ValueError("Валюта не може бути порожньою.")

    @property
    def rounded_amount(self) -> float:
        return round(self.amount, 2)

    def __add__(self, other: object) -> Money:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Неможливо скласти суми з різними валютами.")
        return Money(amount=round(self.amount + other.amount, 2), currency=self.currency)

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency != other.currency:
            raise ValueError("Неможливо порівняти суми з різними валютами.")
        return self.amount < other.amount

    def __str__(self) -> str:
        return f"{self.amount:.2f} {self.currency}"