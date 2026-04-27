import pytest
from uuid import uuid4
from be_task_ca.item.domain.entities import Item
from be_task_ca.item.domain.exceptions import InvalidItemDataError


class TestItemEntity:
    def test_item_creation_with_valid_data(self):
        """Test creating an Item entity with valid data."""
        item_id = uuid4()
        item = Item(
            id=item_id,
            name="Test Item",
            description="A test item",
            price=29.99,
            stock_quantity=100,
        )

        assert item.id == item_id
        assert item.name == "Test Item"
        assert item.description == "A test item"
        assert item.price == 29.99
        assert item.stock_quantity == 100

    def test_item_creation_with_empty_description(self):
        """Test creating an Item entity with empty description."""
        item_id = uuid4()
        item = Item(
            id=item_id,
            name="Test Item",
            description="",
            price=29.99,
            stock_quantity=100,
        )

        assert item.description == ""

    @pytest.mark.parametrize("invalid_price", [-10.0, -0.01])
    def test_item_creation_with_negative_price(self, invalid_price):
        """Test that Item entity accepts negative prices (validation should be in use case)."""
        item_id = uuid4()
        item = Item(
            id=item_id,
            name="Test Item",
            description="A test item",
            price=invalid_price,
            stock_quantity=100,
        )

        assert item.price == invalid_price

    @pytest.mark.parametrize("invalid_stock", [-1, -100])
    def test_item_creation_with_negative_stock(self, invalid_stock):
        """Test that Item entity accepts negative stock (validation should be in use case)."""
        item_id = uuid4()
        item = Item(
            id=item_id,
            name="Test Item",
            description="A test item",
            price=29.99,
            stock_quantity=invalid_stock,
        )

        assert item.stock_quantity == invalid_stock

    @pytest.mark.parametrize(
        "field,value",
        [
            ("name", ""),
            ("description", ""),
        ],
    )
    def test_item_creation_with_empty_string_fields(self, field, value):
        """Test that Item entity accepts empty strings (validation should be in use case)."""
        item_id = uuid4()
        item_data = {
            "id": item_id,
            "name": "Test Item",
            "description": "A test item",
            "price": 29.99,
            "stock_quantity": 100,
        }
        item_data[field] = value

        item = Item(**item_data)
        assert getattr(item, field) == value


class TestItemDomainExceptions:
    def test_invalid_item_data_error(self):
        """Test InvalidItemDataError exception."""
        error = InvalidItemDataError("Invalid item data: name is required")
        assert str(error) == "Invalid item data: name is required"
        assert isinstance(error, Exception)
