from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from .value_objects import Money


class BasePricingPolicy(ABC):
    """Абстрактний базовий клас (ABC) для політики розрахунку суми замовлення."""

    @abstractmethod
    def calculate_total(self, base_amount: Money) -> Money:
        """Обчислює підсумкову суму з урахуванням політики."""


class StandardPricingPolicy(BasePricingPolicy):
    """Стандартна політика ціноутворення без змін."""

    def calculate_total(self, base_amount: Money) -> Money:
        return base_amount


class DiscountPricingPolicy(BasePricingPolicy):
    """Політика знижки у відсотках (наслідування від ABC)."""

    def __init__(self, discount_percent: float) -> None:
        if not (0.0 <= discount_percent < 100.0):
            raise ValueError("Відсоток знижки має бути в межах [0, 100).")
        self._discount_percent = discount_percent

    def calculate_total(self, base_amount: Money) -> Money:
        factor = 1.0 - (self._discount_percent / 100.0)
        return Money(
            amount=round(base_amount.amount * factor, 2),
            currency=base_amount.currency,
        )


@runtime_checkable
class PaymentProtocol(Protocol):
    """Протокол оплати замовлення."""

    def pay(self, order_id: int, amount: Money) -> bool: ...


@runtime_checkable
class NotificationProtocol(Protocol):
    """Протокол надсилання сповіщень."""

    def notify(self, recipient: str, message: str) -> None: ...