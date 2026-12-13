from abc import ABC, abstractmethod
from typing import Protocol, TypedDict, runtime_checkable


class OrderSummaryDict(TypedDict):
    """Структурований словник (TypedDict) для зведення про замовлення."""

    order_id: str
    customer: str
    items_count: int
    total_amount: float
    is_paid: bool


class BaseReceiptFormatter(ABC):
    """Абстрактний базовий клас (ABC) для форматування чека замовлення."""

    @abstractmethod
    def format_receipt(self, summary: OrderSummaryDict) -> str:
        """Повертає текстове представлення чека."""


class PlainTextReceiptFormatter(BaseReceiptFormatter):
    """Конкретна реалізація форматера чека."""

    def format_receipt(self, summary: OrderSummaryDict) -> str:
        status = "ОПЛАЧЕНО" if summary["is_paid"] else "ОЧІКУЄ ОПЛАТИ"
        return (
            f"Чек #{summary['order_id']} | Клієнт: {summary['customer']} | "
            f"Позицій: {summary['items_count']} | Сума: {summary['total_amount']:.2f} грн | {status}"
        )


@runtime_checkable
class PaymentProtocol(Protocol):
    """Контракт для платіжних провайдерів / стратегій оплати."""

    def pay(self, order_id: str, amount: float) -> bool:
        """Виконує оплату замовлення на вказану суму."""
        ...


@runtime_checkable
class NotificationProtocol(Protocol):
    """Контракт для сервісів сповіщень (клієнт, кухня, лог тощо)."""

    def notify(self, recipient: str, message: str) -> None:
        """Надсилає повідомлення отримувачу."""
        ...