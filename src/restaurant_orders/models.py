from __future__ import annotations

from dataclasses import dataclass, field
from functools import total_ordering
from typing import Iterator, overload

from .exceptions import DomainValidationError, DishNotFoundError, EmptyOrderError


@total_ordering
@dataclass(frozen=True)
class Dish:
    """Незмінний value object страви з підтримкою порівняння за ціною."""

    id: str
    name: str
    price: float
    category: str = "main"

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise DomainValidationError("ID страви не може бути порожнім.")
        if not self.name.strip():
            raise DomainValidationError("Назва страви не може бути порожньою.")
        if self.price <= 0:
            raise DomainValidationError("Ціна страви має бути більшою за 0.")

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Dish):
            return NotImplemented
        return self.price < other.price


@dataclass
class Menu:
    """Меню ресторану з керуванням стравами та пошуком найдорожчої позиції."""

    name: str
    _dishes: dict[str, Dish] = field(default_factory=dict)

    def add_dish(self, dish: Dish) -> None:
        self._dishes[dish.id] = dish

    def get_dish(self, dish_id: str) -> Dish:
        if dish_id not in self._dishes:
            raise DishNotFoundError(f"Страву з id='{dish_id}' не знайдено в меню.")
        return self._dishes[dish_id]

    def most_expensive_dish(self) -> Dish:
        if not self._dishes:
            raise DishNotFoundError("Меню порожнє — неможливо визначити найдорожчу страву.")
        return max(self._dishes.values(), key=lambda d: d.price)

    def __iter__(self) -> Iterator[Dish]:
        return iter(self._dishes.values())

    def __contains__(self, item: object) -> bool:
        if isinstance(item, Dish):
            return item.id in self._dishes
        if isinstance(item, str):
            return item in self._dishes
        return False

    def __len__(self) -> int:
        return len(self._dishes)


@dataclass(frozen=True)
class OrderItem:
    """Позиція замовлення: страва та її кількість."""

    dish: Dish
    quantity: int = 1

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise DomainValidationError("Кількість страв має бути більшою за 0.")

    @property
    def subtotal(self) -> float:
        return round(self.dish.price * self.quantity, 2)


class OrderItemCollection:
    """Кастомна колекція позицій замовлення з __getitem__, __iter__, __contains__."""

    def __init__(self, items: list[OrderItem] | None = None) -> None:
        self._items: list[OrderItem] = list(items) if items else []

    def append(self, item: OrderItem) -> None:
        for idx, existing in enumerate(self._items):
            if existing.dish.id == item.dish.id:
                self._items[idx] = OrderItem(
                    dish=existing.dish,
                    quantity=existing.quantity + item.quantity,
                )
                return
        self._items.append(item)

    @overload
    def __getitem__(self, index: int) -> OrderItem: ...

    @overload
    def __getitem__(self, index: slice) -> list[OrderItem]: ...

    def __getitem__(self, index: int | slice) -> OrderItem | list[OrderItem]:
        return self._items[index]

    def __iter__(self) -> Iterator[OrderItem]:
        return iter(self._items)

    def __contains__(self, item: object) -> bool:
        if isinstance(item, OrderItem):
            return item in self._items
        if isinstance(item, Dish):
            return any(i.dish.id == item.id for i in self._items)
        return False

    def __len__(self) -> int:
        return len(self._items)


@dataclass
class Order:
    """Замовлення клієнта з підтримкою додавання страв, підрахунку суми та __add__."""

    id: str
    customer: str
    items: OrderItemCollection = field(default_factory=OrderItemCollection)
    is_paid: bool = False

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise DomainValidationError("ID замовлення не може бути порожнім.")
        if not self.customer.strip():
            raise DomainValidationError("Ім'я клієнта не може бути порожнім.")

    def add_dish(self, dish: Dish, quantity: int = 1) -> None:
        self.items.append(OrderItem(dish=dish, quantity=quantity))

    def total_amount(self) -> float:
        if not self.items:
            raise EmptyOrderError(f"Замовлення '{self.id}' не містить жодної страви.")
        return round(sum(item.subtotal for item in self.items), 2)

    def most_expensive_dish(self) -> Dish:
        if not self.items:
            raise EmptyOrderError(f"Замовлення '{self.id}' порожнє.")
        return max((item.dish for item in self.items), key=lambda d: d.price)

    def __add__(self, other: Order) -> Order:
        if not isinstance(other, Order):
            return NotImplemented
        merged_items = OrderItemCollection(list(self.items))
        for item in other.items:
            merged_items.append(item)
        return Order(
            id=f"{self.id}+{other.id}",
            customer=self.customer,
            items=merged_items,
            is_paid=False,
        )