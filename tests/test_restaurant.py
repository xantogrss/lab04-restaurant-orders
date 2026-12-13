from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from restaurant_orders import (  # noqa: E402
    CardPaymentStrategy,
    ConsoleNotificationStrategy,
    Dish,
    DishNotFoundError,
    DomainValidationError,
    EmptyOrderError,
    InMemoryRepository,
    Menu,
    Order,
    OrderNotFoundError,
    RestaurantService,
    clamp_amount,
)


class DummyNotifier:
    def __init__(self) -> None:
        self.messages: list[tuple[str, str]] = []

    def notify(self, recipient: str, message: str) -> None:
        self.messages.append((recipient, message))


def make_service() -> tuple[RestaurantService, DummyNotifier]:
    menu = Menu(name="Тестове меню")
    menu.add_dish(Dish(id="1", name="Суп", price=120.0))
    menu.add_dish(Dish(id="2", name="Стейк", price=480.0))
    menu.add_dish(Dish(id="3", name="Чай", price=60.0))

    repo = InMemoryRepository[Order]()
    notifier = DummyNotifier()
    service = RestaurantService(
        menu=menu,
        order_repo=repo,
        payment_strategy=CardPaymentStrategy(),
        notification_strategy=notifier,
    )
    return service, notifier


def test_create_order_and_calculate_total() -> None:
    service, notifier = make_service()
    service.create_order("O-1", "Клієнт 1")
    service.add_dish_to_order("O-1", "1", quantity=2)  # 240.0
    service.add_dish_to_order("O-1", "3", quantity=1)  # 60.0

    assert service.calculate_order_total("O-1") == 300.0
    assert len(notifier.messages) == 1


def test_most_expensive_and_average_order_value() -> None:
    service, _ = make_service()
    service.create_order("O-1", "Аліса")
    service.add_dish_to_order("O-1", "2", quantity=1)  # 480.0

    service.create_order("O-2", "Богдан")
    service.add_dish_to_order("O-2", "1", quantity=1)  # 120.0

    assert service.most_expensive_dish().name == "Стейк"
    assert service.most_expensive_dish("O-1").name == "Стейк"
    assert service.average_order_value() == 300.0


def test_custom_collection_and_order_addition() -> None:
    d1 = Dish(id="1", name="Суп", price=120.0)
    d2 = Dish(id="2", name="Стейк", price=480.0)

    o1 = Order(id="O-1", customer="Клієнт")
    o1.add_dish(d1, 1)

    o2 = Order(id="O-2", customer="Клієнт")
    o2.add_dish(d1, 2)
    o2.add_dish(d2, 1)

    combined = o1 + o2
    assert len(combined.items) == 2
    assert d1 in combined.items
    assert combined.items[0].quantity == 3
    assert combined.total_amount() == 840.0


def test_dish_ordering_and_validation_errors() -> None:
    cheap = Dish(id="1", name="Чай", price=50.0)
    expensive = Dish(id="2", name="Стейк", price=500.0)
    assert cheap < expensive
    assert expensive > cheap

    with pytest.raises(DomainValidationError):
        Dish(id="", name="Без ID", price=100.0)

    with pytest.raises(DomainValidationError):
        Dish(id="3", name="Безкоштовно", price=0.0)


def test_exceptions_and_helpers() -> None:
    service, _ = make_service()
    service.create_order("O-EMPTY", "Клієнт")

    with pytest.raises(EmptyOrderError):
        service.calculate_order_total("O-EMPTY")

    with pytest.raises(DishNotFoundError):
        service.add_dish_to_order("O-EMPTY", "999")

    with pytest.raises(OrderNotFoundError):
        service.calculate_order_total("UNKNOWN")

    assert clamp_amount(50.0, 100.0) == 100.0
    assert isinstance(ConsoleNotificationStrategy(), object)