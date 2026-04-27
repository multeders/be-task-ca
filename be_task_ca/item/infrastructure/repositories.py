from typing import List, Optional
from uuid import UUID

from ...in_memory_storage import InMemoryStorage
from ..domain.entities import Item
from ..domain.repositories import ItemRepository


class InMemoryItemRepository(ItemRepository):
    def __init__(self, storage: InMemoryStorage):
        self._storage = storage

    def save(self, item: Item) -> None:
        with self._storage.lock:
            self._storage.items[item.id] = self._storage.copy_item(item)

    def find_by_id(self, item_id: UUID) -> Optional[Item]:
        with self._storage.lock:
            item = self._storage.items.get(item_id)
            return self._storage.copy_item(item) if item else None

    def find_all(self) -> List[Item]:
        with self._storage.lock:
            return [
                self._storage.copy_item(item) for item in self._storage.items.values()
            ]
