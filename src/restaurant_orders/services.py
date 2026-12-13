from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Generic, TypeVar

from .exceptions import DishNotFoundError, PaymentFailedError
from .models import Dish, Menu, Order
from .protocols import NotificationProtocol, PaymentProtocol
from .repositories import InMemoryRepository

ServiceEntityT = TypeVar("ServiceEntityT")


class GenericCrudService(Generic[ServiceEntityT]):
    """Generic-сервіс поверх репозиторію."""

    def __init__(self, repo: InMemoryRepository[ServiceEntityT]) -> None:  # type: ignore[type-var]
        self._repo = repo


@dataclass
class CardPaymentStrategy:
    """Стратегія оплати банківською карткою."""

    provider_name: str = "MonobankAcquiring"

    def pay(self, order_id: str, amount: float) -> bool:
        return amount > 0 and bool(order_id)


@dataclass
class CashPaymentStrategy:
    """Стратегія оплати готівкою."""

    def pay(self, order_id: str, amount: float) -> bool:
        return amount > 0 and bool(order_id)


@dataclass
class ConsoleNotificationStrategy:
    """Стратегія сповіщень у консоль."""

    prefix: str = "[NOTIFY]"

    def notify(self, recipient: str, message: str) -> None:
        print(f"{self.prefix} -> {recipient}: {message}")


class RestaurantService:
    """Основний сервіс обліку замовлень ресторану."""

    def __init__(
        self,
        menu: Menu,
        order_repo: InMemoryRepository[Order],
        payment_strategy: PaymentProtocol,
        notification_strategy: NotificationProtocol,
    ) -> None:
        self._menu = menu
        self._orders = order_repo
        self._payment = payment_strategy
        self._notifier = notification_strategy

    def create_order(self, order_id: str, customer: str) -> Order:
        order = Order(id=order_id, customer=customer)
        self._orders.add(order)
        self._notifier.notify(customer, f"Створено замовлення #{order_id}.")
        return order

    def add_dish_to_order(self, order_id: str, dish_id: str, quantity: int = 1) -> Order:
        order = self._orders.get(order_id)
        dish = self._menu.get_dish(dish_id)
        order.add_dish(dish, quantity=quantity)
        return order

    def calculate_order_total(self, order_id: str) -> float:
        order = self._orders.get(order_id)
        return order.total_amount()

    def most_expensive_dish(self, order_id: str | None = None) -> Dish:
        if order_id is not None:
            return self._orders.get(order_id).most_expensive_dish()
        return self._menu.most_expensive_dish()

    def average_order_value(self) -> float:
        orders = self._orders.list_all()
        if not orders:
            return 0.0
        totals = [order.total_amount() for order in orders]
        return round(sum(totals) / len(totals), 2)

    def checkout_order(self, order_id: str) -> bool:
        order = self._orders.get(order_id)
        amount = order.total_amount()
        success = self._payment.pay(order.id, amount)
        if not success:
            raise PaymentFailedError(f"Не вдалося провести оплату для замовлення '{order.id}'.")
        order.is_paid = True
        self._notifier.notify(order.customer, f"Замовлення #{order.id} оплачено ({amount:.2f} грн).")
        return True


class DIContainer:
    """Простий ручний Dependency Injection контейнер."""

    def __init__(self) -> None:
        self._factories: dict[str, Callable[[DIContainer], object]] = {}
        self._singletons: dict[str, object] = {}

    def register_singleton(self, key: str, factory: Callable[[DIContainer], object]) -> None:
        self._factories[key] = factory
        self._singletons[key] = None

    def register_transient(self, key: str, factory: Callable[[DIContainer], object]) -> None:
        self._factories[key] = factory

    def resolve(self, key: str) -> object:
        if key not in self._factories:
            raise DishNotFoundError(f"Залежність '{key}' не зареєстрована в DI-контейнері.")
        if key in self._singletons:
            if self._singletons[key] is None:
                self._singletons[key] = self._factories[key](self)
            return self._singletons[key]
        return self._factories[key](self)
    def get_order_summary(self, order_id: str) -> "OrderSummaryDict":
        from .protocols import OrderSummaryDict

        order = self._orders.get(order_id)
        return OrderSummaryDict(
            order_id=order.id,
            customer=order.customer,
            items_count=len(order.items),
            total_amount=order.total_amount(),
            is_paid=order.is_paid,
        )