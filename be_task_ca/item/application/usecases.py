from uuid import uuid4
from typing import List

from ..domain.entities import Item
from ..domain.repositories import ItemRepository
from ..domain.exceptions import InvalidItemDataError


class CreateItemUseCase:
    def __init__(self, item_repo: ItemRepository):
        self._item_repo = item_repo

    def execute(
        self, name: str, description: str, price: float, stock_quantity: int
    ) -> Item:
        # Validate required fields
        if not name:
            raise InvalidItemDataError("Name is required")
        if price <= 0:
            raise InvalidItemDataError("Price must be greater than 0")
        if stock_quantity < 0:
            raise InvalidItemDataError("Stock quantity cannot be negative")

        # Handle None description
        if description is None:
            description = ""

        item = Item(
            id=uuid4(),
            name=name,
            description=description,
            price=price,
            stock_quantity=stock_quantity,
        )
        self._item_repo.save(item)
        return item


class GetAllItemsUseCase:
    def __init__(self, item_repo: ItemRepository):
        self._item_repo = item_repo

    def execute(self) -> List[Item]:
        return self._item_repo.find_all()
