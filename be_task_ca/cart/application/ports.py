from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..domain.entities import Cart


class CartRepository(ABC):
    @abstractmethod
    def save_cart(self, cart: Cart) -> None:
        pass

    @abstractmethod
    def find_by_user_id(self, user_id: UUID) -> Optional[Cart]:
        pass


class InventoryPort(ABC):
    @abstractmethod
    def has_available_stock(self, item_id: UUID, quantity: int) -> bool:
        pass
