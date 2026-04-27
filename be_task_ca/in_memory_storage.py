from copy import deepcopy
from dataclasses import dataclass, field
from threading import RLock
from uuid import UUID

from .cart.domain.entities import CartItem
from .item.domain.entities import Item
from .user.domain.entities import User


@dataclass
class InMemoryStorage:
    users: dict[UUID, User] = field(default_factory=dict)
    items: dict[UUID, Item] = field(default_factory=dict)
    carts: dict[UUID, dict[UUID, CartItem]] = field(default_factory=dict)
    lock: RLock = field(default_factory=RLock)

    def copy_user(self, user: User) -> User:
        return deepcopy(user)

    def copy_item(self, item: Item) -> Item:
        return deepcopy(item)

    def copy_cart_item(self, cart_item: CartItem) -> CartItem:
        return deepcopy(cart_item)

    def clear(self) -> None:
        with self.lock:
            self.users.clear()
            self.items.clear()
            self.carts.clear()
