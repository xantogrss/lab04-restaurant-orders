from __future__ import annotations

from typing import Generic, Protocol, TypeVar

from .exceptions import OrderNotFoundError


class Identifiable(Protocol):
    """Протокол сутності, яка має строковий ідентифікатор id."""

    id: str


EntityT = TypeVar("EntityT", bound=Identifiable)
NumericTotalT = TypeVar("NumericTotalT", int, float)


class RepositoryProtocol(Protocol[EntityT]):
    """Параметризований інтерфейс репозиторію."""

    def add(self, entity: EntityT) -> None: ...

    def get(self, entity_id: str) -> EntityT: ...

    def list_all(self) -> list[EntityT]: ...


class InMemoryRepository(Generic[EntityT]):
    """Generic-репозиторій у пам'яті для будь-яких сутностей з атрибутом id."""

    def __init__(self) -> None:
        self._storage: dict[str, EntityT] = {}

    def add(self, entity: EntityT) -> None:
        self._storage[entity.id] = entity

    def get(self, entity_id: str) -> EntityT:
        if entity_id not in self._storage:
            raise OrderNotFoundError(f"Запис з id='{entity_id}' не знайдено.")
        return self._storage[entity_id]

    def list_all(self) -> list[EntityT]:
        return list(self._storage.values())


def clamp_amount(value: NumericTotalT, floor: NumericTotalT) -> NumericTotalT:
    """Приклад constrained TypeVar для числових підсумків."""
    return floor if value < floor else value