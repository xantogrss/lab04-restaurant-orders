from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import overload

from .value_objects import Money


@dataclass
class Dish:
    """Сутність страви в меню ресторану."""

    id: int
    name: str
    price: Money
    category: str = "main"

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Назва страви не може бути порожньою.")
        if self.price.amount <= 0:
            raise ValueError("Ціна страви має бути більшою за 0.")

    def __str__(self) -> str:
        return f"{self.name} ({self.price})"


@dataclass
class OrderItem:
    """Позиція замовлення (страва + кількість)."""

    dish: Dish
    quantity: int = 1

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Кількість порцій має бути більшою за 0.")

    @property
    def total(self) -> Money:
        return Money(
            amount=round(self.dish.price.amount * self.quantity, 2),
            currency=self.dish.price.currency,
        )

    def __str__(self) -> str:
        return f"{self.dish.name} x{self.quantity} = {self.total}"


@dataclass
class OrderItemCollection:
    """Контейнер позицій замовлення з підтримкою dunder-методів."""

    _items: list[OrderItem] = field(default_factory=list)

    def add_item(self, dish: Dish, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Кількість порцій має бути більшою за 0.")
        for index, existing in enumerate(self._items):
            if existing.dish.id == dish.id:
                self._items[index] = OrderItem(
                    dish=existing.dish,
                    quantity=existing.quantity + quantity,
                )
                return
        self._items.append(OrderItem(dish=dish, quantity=quantity))

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[OrderItem]:
        return iter(self._items)

    def __contains__(self, item: object) -> bool:
        if isinstance(item, int):
            return any(existing.dish.id == item for existing in self._items)
        if isinstance(item, Dish):
            return any(existing.dish.id == item.id for existing in self._items)
        if isinstance(item, OrderItem):
            return item in self._items
        return False

    @overload
    def __getitem__(self, index: int) -> OrderItem: ...

    @overload
    def __getitem__(self, index: slice) -> list[OrderItem]: ...

    def __getitem__(self, index: int | slice) -> OrderItem | list[OrderItem]:
        return self._items[index]


@dataclass
class Menu:
    """Меню ресторану з інкапсульованим списком страв."""

    name: str
    _dishes: dict[int, Dish] = field(default_factory=dict)

    def add_dish(self, dish: Dish) -> None:
        self._dishes[dish.id] = dish

    def get_dish(self, dish_id: int) -> Dish:
        if dish_id not in self._dishes:
            raise KeyError(f"Страву з id={dish_id} не знайдено в меню.")
        return self._dishes[dish_id]

    def all_dishes(self) -> list[Dish]:
        return list(self._dishes.values())

    def most_expensive_dish(self) -> Dish:
        if not self._dishes:
            raise ValueError("Меню порожнє.")
        return max(self._dishes.values(), key=lambda d: d.price)


@dataclass
class Order:
    """Замовлення клієнта."""

    id: int
    customer_name: str
    items: OrderItemCollection = field(default_factory=OrderItemCollection)
    is_paid: bool = False

    def add_dish(self, dish: Dish, quantity: int = 1) -> None:
        if self.is_paid:
            raise ValueError("Неможливо змінити вже оплачене замовлення.")
        self.items.add_item(dish=dish, quantity=quantity)

    def total_amount(self) -> Money:
        if len(self.items) == 0:
            raise ValueError(f"Замовлення #{self.id} не містить страв.")
        currency = self.items[0].dish.price.currency
        total = Money(amount=0.0, currency=currency)
        for item in self.items:
            total = total + item.total
        return total

    def most_expensive_dish(self) -> Dish:
        if len(self.items) == 0:
            raise ValueError(f"Замовлення #{self.id} порожнє.")
        return max((item.dish for item in self.items), key=lambda d: d.price)

    def mark_paid(self) -> None:
        if len(self.items) == 0:
            raise ValueError("Неможливо оплатити порожнє замовлення.")
        self.is_paid = True

    def __len__(self) -> int:
        return len(self.items)

    def __add__(self, other: object) -> Order:
        if not isinstance(other, Order):
            return NotImplemented
        merged = Order(
            id=self.id * 100 + other.id,
            customer_name=self.customer_name,
            is_paid=False,
        )
        for item in self.items:
            merged.add_dish(item.dish, item.quantity)
        for item in other.items:
            merged.add_dish(item.dish, item.quantity)
        return merged