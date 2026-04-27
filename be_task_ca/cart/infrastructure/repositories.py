from typing import Optional
from uuid import UUID

from ...in_memory_storage import InMemoryStorage
from ..domain.entities import Cart, CartItem
from ..application.ports import CartRepository


class InMemoryCartRepository(CartRepository):
    def __init__(self, storage: InMemoryStorage):
        self._storage = storage

    def save_cart(self, cart: Cart) -> None:
        with self._storage.lock:
            self._storage.carts[cart.user_id] = {
                item.item_id: self._storage.copy_cart_item(item) for item in cart.items
            }

    def find_by_user_id(self, user_id: UUID) -> Optional[Cart]:
        with self._storage.lock:
            stored_items = self._storage.carts.get(user_id)
            if not stored_items:
                return None

            return Cart(
                user_id=user_id,
                items=[
                    self._storage.copy_cart_item(item) for item in stored_items.values()
                ],
            )
