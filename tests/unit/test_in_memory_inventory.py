from uuid import uuid4

from be_task_ca.in_memory_storage import InMemoryStorage
from be_task_ca.in_memory_inventory import InMemoryInventoryPort
from be_task_ca.item.domain.entities import Item


class TestInMemoryInventoryPort:
    def test_has_available_stock_when_item_exists_and_stock_is_enough(self):
        storage = InMemoryStorage()
        item_id = uuid4()
        storage.items[item_id] = Item(
            id=item_id,
            name="Test Item",
            description="A test item",
            price=10.0,
            stock_quantity=5,
        )
        inventory = InMemoryInventoryPort(storage)

        assert inventory.has_available_stock(item_id, 3) is True

    def test_has_available_stock_returns_false_when_item_does_not_exist(self):
        inventory = InMemoryInventoryPort(InMemoryStorage())

        assert inventory.has_available_stock(uuid4(), 1) is False

    def test_has_available_stock_returns_false_when_stock_is_too_low(self):
        storage = InMemoryStorage()
        item_id = uuid4()
        storage.items[item_id] = Item(
            id=item_id,
            name="Test Item",
            description="A test item",
            price=10.0,
            stock_quantity=2,
        )
        inventory = InMemoryInventoryPort(storage)

        assert inventory.has_available_stock(item_id, 3) is False
