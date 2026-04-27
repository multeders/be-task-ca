from pydantic import BaseModel
from uuid import UUID
from typing import List

from .domain.entities import Cart, CartItem


class CartItemResponse(BaseModel):
    item_id: UUID
    quantity: int

    @classmethod
    def from_domain(cls, cart_item: CartItem) -> "CartItemResponse":
        return cls(item_id=cart_item.item_id, quantity=cart_item.quantity)


class CartResponse(BaseModel):
    user_id: UUID
    items: List[CartItemResponse]

    @classmethod
    def from_domain(cls, cart: Cart) -> "CartResponse":
        return cls(
            user_id=cart.user_id,
            items=[CartItemResponse.from_domain(item) for item in cart.items],
        )
