from pydantic import BaseModel
from uuid import UUID
from typing import List

from .domain.entities import Item


class CreateItemRequest(BaseModel):
    name: str
    description: str | None = None
    price: float
    quantity: int


class CreateItemResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    price: float
    quantity: int

    @classmethod
    def from_domain(cls, item: Item) -> "CreateItemResponse":
        return cls(
            id=item.id,
            name=item.name,
            description=item.description,
            price=item.price,
            quantity=item.stock_quantity,
        )


class GetItemResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    price: float
    quantity: int

    @classmethod
    def from_domain(cls, item: Item) -> "GetItemResponse":
        return cls(
            id=item.id,
            name=item.name,
            description=item.description,
            price=item.price,
            quantity=item.stock_quantity,
        )


class AllItemsResponse(BaseModel):
    items: List[GetItemResponse]
