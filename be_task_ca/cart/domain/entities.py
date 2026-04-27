from dataclasses import dataclass
from typing import List
from uuid import UUID


@dataclass
class CartItem:
    item_id: UUID
    quantity: int


@dataclass
class Cart:
    user_id: UUID
    items: List[CartItem]
