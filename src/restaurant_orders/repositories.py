from __future__ import annotations

from typing import Generic, Protocol, TypeVar


class Identifiable(Protocol):
    id: int


EntityT = TypeVar("EntityT", bound=Identifiable)
NumericT = TypeVar("NumericT", int, float)


def double_value(value: NumericT) -> NumericT:
    return value * 2  # type: ignore[return-value]


class RepositoryProtocol(Protocol[EntityT]):
    def add(self, entity: EntityT) -> None: ...
    def get(self, entity_id: int) -> EntityT | None: ...
    def list_all(self) -> list[EntityT]: ...


class InMemoryRepository(Generic[EntityT]):
    """Узагальнений репозиторій у пам'яті для будь-якої сутності з полем id: int."""

    def __init__(self) -> None:
        self._items: dict[int, EntityT] = {}

    def add(self, entity: EntityT) -> None:
        self._items[entity.id] = entity

    def get(self, entity_id: int) -> EntityT | None:
        return self._items.get(entity_id)

    def list_all(self) -> list[EntityT]:
        return list(self._items.values())