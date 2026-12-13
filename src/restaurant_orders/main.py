from __future__ import annotations

from .dto import build_order_summary
from .models import Dish, Menu, Order
from .protocols import DiscountPricingPolicy
from .repositories import InMemoryRepository
from .services import (
    CardPaymentAdapter,
    ConsoleNotifier,
    DIContainer,
    RestaurantService,
)
from .value_objects import Money


def _create_menu() -> Menu:
    menu = Menu(name="Основне меню")
    menu.add_dish(Dish(id=1, name="Борщ український", price=Money(165.0), category="first"))
    menu.add_dish(Dish(id=2, name="Вареники з картоплею", price=Money(140.0), category="main"))
    menu.add_dish(Dish(id=3, name="Стейк рибай", price=Money(590.0), category="grill"))
    menu.add_dish(Dish(id=4, name="Узвар", price=Money(55.0), category="drinks"))
    return menu


def main() -> None:
    container = DIContainer()
    container.register_singleton("menu", lambda _: _create_menu())
    container.register_singleton("repo", lambda _: InMemoryRepository[Order]())
    container.register_transient("payment", lambda _: CardPaymentAdapter())
    container.register_singleton("notifier", lambda _: ConsoleNotifier())
    container.register_singleton("pricing", lambda _: DiscountPricingPolicy(10.0))

    menu_obj = container.resolve("menu")
    repo_obj = container.resolve("repo")
    payment_obj = container.resolve("payment")
    notifier_obj = container.resolve("notifier")
    pricing_obj = container.resolve("pricing")

    assert isinstance(menu_obj, Menu)
    assert isinstance(repo_obj, InMemoryRepository)
    assert isinstance(payment_obj, CardPaymentAdapter)
    assert isinstance(notifier_obj, ConsoleNotifier)
    assert isinstance(pricing_obj, DiscountPricingPolicy)

    service = RestaurantService(
        menu=menu_obj,
        order_repository=repo_obj,
        payment_gateway=payment_obj,
        notifier=notifier_obj,
        pricing_policy=pricing_obj,
    )

    order1 = service.create_order(order_id=101, customer_name="Людмила")
    service.add_dish_to_order(101, dish_id=1, quantity=1)
    service.add_dish_to_order(101, dish_id=3, quantity=1)

    order2 = service.create_order(order_id=102, customer_name="Олександр")
    service.add_dish_to_order(102, dish_id=2, quantity=2)

    print("Сума замовлення #101 (зі знижкою 10%):", service.calculate_order_total(101))
    print("Найдорожча страва в меню:", service.most_expensive_dish())
    print("Найдорожча страва в #101:", service.most_expensive_dish(101))
    print("Середня вартість замовлення:", service.average_order_value())
    print("Кількість позицій у #101:", len(order1))
    print("Страва #3 у #101:", 3 in order1.items)

    merged = order1 + order2
    print("Об'єднане замовлення позицій:", len(merged))

    service.checkout_order(101)
    summary = build_order_summary(order1, note="Демонстраційний сценарій")
    print("Зведення замовлення (TypedDict):", summary)
    print("Оплачено:", order2.is_paid)


if __name__ == "__main__":
    main()