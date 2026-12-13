from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .models import Dish, Menu, Order
from .protocols import (
    BasePricingPolicy,
    NotificationProtocol,
    PaymentProtocol,
    StandardPricingPolicy,
)
from .repositories import InMemoryRepository
from .value_objects import Money


@dataclass
class CardPaymentAdapter:
    """Реалізація PaymentProtocol для безготівкової оплати."""

    provider: str = "CardTerminal"

    def pay(self, order_id: int, amount: Money) -> bool:
        return amount.amount > 0 and order_id > 0


@dataclass
class CashPaymentAdapter:
    """Реалізація PaymentProtocol для оплати готівкою."""

    def pay(self, order_id: int, amount: Money) -> bool:
        return amount.amount > 0 and order_id > 0


@dataclass
class ConsoleNotifier:
    """Реалізація NotificationProtocol для виводу сповіщень у консоль."""

    channel: str = "CONSOLE"

    def notify(self, recipient: str, message: str) -> None:
        print(f"[{self.channel}] -> {recipient}: {message}")


class RestaurantService:
    """Application service для управління замовленнями ресторану."""

    def __init__(
        self,
        menu: Menu,
        order_repository: InMemoryRepository[Order],
        payment_gateway: PaymentProtocol,
        notifier: NotificationProtocol,
        pricing_policy: BasePricingPolicy | None = None,
    ) -> None:
        self._menu = menu
        self._orders = order_repository
        self._payment = payment_gateway
        self._notifier = notifier
        self._pricing_policy: BasePricingPolicy = pricing_policy or StandardPricingPolicy()

    def create_order(self, order_id: int, customer_name: str) -> Order:
        if not customer_name.strip():
            raise ValueError("Ім'я клієнта не може бути порожнім.")
        order = Order(id=order_id, customer_name=customer_name)
        self._orders.add(order)
        self._notifier.notify(customer_name, f"Створено замовлення #{order_id}.")
        return order

    def add_dish_to_order(self, order_id: int, dish_id: int, quantity: int = 1) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"Замовлення #{order_id} не знайдено.")
        dish = self._menu.get_dish(dish_id)
        order.add_dish(dish, quantity=quantity)
        return order

    def calculate_order_total(self, order_id: int) -> Money:
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"Замовлення #{order_id} не знайдено.")
        raw_total = order.total_amount()
        return self._pricing_policy.calculate_total(raw_total)

    def most_expensive_dish(self, order_id: int | None = None) -> Dish:
        if order_id is None:
            return self._menu.most_expensive_dish()
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"Замовлення #{order_id} не знайдено.")
        return order.most_expensive_dish()

    def average_order_value(self) -> Money:
        orders = self._orders.list_all()
        if not orders:
            return Money(amount=0.0, currency="UAH")
        currency = orders[0].total_amount().currency
        total_sum = Money(amount=0.0, currency=currency)
        for order in orders:
            total_sum = total_sum + self._pricing_policy.calculate_total(order.total_amount())
        return Money(
            amount=round(total_sum.amount / len(orders), 2),
            currency=currency,
        )

    def checkout_order(self, order_id: int) -> bool:
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"Замовлення #{order_id} не знайдено.")
        amount_to_pay = self.calculate_order_total(order_id)
        paid = self._payment.pay(order.id, amount_to_pay)
        if not paid:
            raise RuntimeError(f"Оплата замовлення #{order.id} не пройшла.")
        order.mark_paid()
        self._notifier.notify(
            order.customer_name,
            f"Замовлення #{order.id} оплачено на суму {amount_to_pay}.",
        )
        return True


class DIContainer:
    """Простий контейнер впровадження залежностей (singleton та transient)."""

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
            raise KeyError(f"Залежність '{key}' не зареєстрована.")
        if key in self._singletons:
            if self._singletons[key] is None:
                self._singletons[key] = self._factories[key](self)
            return self._singletons[key]
        return self._factories[key](self)