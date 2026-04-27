from uuid import UUID

from .cart.application.ports import InventoryPort
from .in_memory_storage import InMemoryStorage


class InMemoryInventoryPort(InventoryPort):
    def __init__(self, storage: InMemoryStorage):
        self._storage = storage

    def has_available_stock(self, item_id: UUID, quantity: int) -> bool:
        with self._storage.lock:
            item = self._storage.items.get(item_id)
            if not item:
                return False
            return item.stock_quantity >= quantity
