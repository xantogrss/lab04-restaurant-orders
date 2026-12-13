from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from restaurant_orders import (  # noqa: E402
    CardPaymentStrategy,
    CashPaymentStrategy,
    ConsoleNotificationStrategy,
    DIContainer,
    Dish,
    InMemoryRepository,
    Menu,
    NotificationProtocol,
    Order,
    PaymentProtocol,
    RestaurantService,
)


def build_container() -> DIContainer:
    container = DIContainer()

    container.register_singleton("menu", lambda _: _build_sample_menu())
    container.register_singleton("order_repo", lambda _: InMemoryRepository[Order]())
    container.register_transient("payment", lambda _: CardPaymentStrategy())
    container.register_singleton("notifier", lambda _: ConsoleNotificationStrategy())
    container.register_singleton(
        "restaurant_service",
        lambda c: RestaurantService(
            menu=c.resolve("menu"),  # type: ignore[arg-type]
            order_repo=c.resolve("order_repo"),  # type: ignore[arg-type]
            payment_strategy=c.resolve("payment"),  # type: ignore[arg-type]
            notification_strategy=c.resolve("notifier"),  # type: ignore[arg-type]
        ),
    )
    return container


def _build_sample_menu() -> Menu:
    menu = Menu(name="Основне меню")
    for dish in [
        Dish(id="D-01", name="Борщ український", price=165.0, category="first"),
        Dish(id="D-02", name="Вареники з картоплею", price=140.0, category="main"),
        Dish(id="D-03", name="Стейк рибай", price=590.0, category="grill"),
        Dish(id="D-04", name="Лимонад домашній", price=85.0, category="drinks"),
    ]:
        menu.add_dish(dish)
    return menu


def main() -> None:
    container = build_container()
    service: RestaurantService = container.resolve("restaurant_service")  # type: ignore[assignment]

    payment_strategy = container.resolve("payment")
    notifier_strategy = container.resolve("notifier")
    print(f"PaymentProtocol check: {isinstance(payment_strategy, PaymentProtocol)}")
    print(f"NotificationProtocol check: {isinstance(notifier_strategy, NotificationProtocol)}")

    # 1. Створення замовлень і додавання страв
    order1 = service.create_order("ORD-101", "Людмила")
    service.add_dish_to_order("ORD-101", "D-01", quantity=1)
    service.add_dish_to_order("ORD-101", "D-03", quantity=1)

    order2 = service.create_order("ORD-102", "Олександр")
    service.add_dish_to_order("ORD-102", "D-02", quantity=2)
    service.add_dish_to_order("ORD-102", "D-04", quantity=2)

    # 2. Сума замовлення, найдорожча страва та середня вартість замовлення
    print(f"Сума замовлення ORD-101: {service.calculate_order_total('ORD-101'):.2f} грн")
    print(f"Сума замовлення ORD-102: {service.calculate_order_total('ORD-102'):.2f} грн")
    print(f"Найдорожча страва в меню: {service.most_expensive_dish().name}")
    print(f"Найдорожча страва в ORD-101: {service.most_expensive_dish('ORD-101').name}")
    print(f"Середня вартість замовлення: {service.average_order_value():.2f} грн")

    # 3. Арифметичний метод __add__ та кастомна колекція
    merged_order = order1 + order2
    print(f"Об'єднане замовлення {merged_order.id}, позицій: {len(merged_order.items)}")
    print(f"Перша позиція в колекції: {merged_order.items[0].dish.name}")

    # 4. Оплата з перемиканням стратегії оплати на готівку
    service._payment = CashPaymentStrategy()
    service.checkout_order("ORD-101")
    service.checkout_order("ORD-102")


if __name__ == "__main__":
    main()