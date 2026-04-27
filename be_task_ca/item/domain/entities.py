from dataclasses import dataclass
from typing import Optional
from uuid import UUID


@dataclass
class Item:
    id: UUID
    name: str
    description: str
    price: float
    stock_quantity: int
