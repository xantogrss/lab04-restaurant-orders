from typing import Protocol, runtime_checkable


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