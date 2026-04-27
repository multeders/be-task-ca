import pytest
from uuid import uuid4
from be_task_ca.cart.domain.entities import Cart, CartItem
from be_task_ca.cart.domain.exceptions import (
    InsufficientStockError,
    InvalidCartOperationError,
)


class TestCartItemEntity:
    def test_cart_item_creation_with_valid_data(self):
        """Test creating a CartItem entity with valid data."""
        item_id = uuid4()
        cart_item = CartItem(item_id=item_id, quantity=5)

        assert cart_item.item_id == item_id
        assert cart_item.quantity == 5

    @pytest.mark.parametrize("invalid_quantity", [0, -1, -10])
    def test_cart_item_creation_with_invalid_quantity(self, invalid_quantity):
        """Test that CartItem entity accepts any quantity (validation should be in use case)."""
        item_id = uuid4()
        cart_item = CartItem(item_id=item_id, quantity=invalid_quantity)

        assert cart_item.quantity == invalid_quantity


class TestCartEntity:
    def test_cart_creation_with_valid_data(self):
        """Test creating a Cart entity with valid data."""
        user_id = uuid4()
        item_id1 = uuid4()
        item_id2 = uuid4()

        items = [
            CartItem(item_id=item_id1, quantity=2),
            CartItem(item_id=item_id2, quantity=3),
        ]

        cart = Cart(user_id=user_id, items=items)

        assert cart.user_id == user_id
        assert len(cart.items) == 2
        assert cart.items[0].item_id == item_id1
        assert cart.items[0].quantity == 2
        assert cart.items[1].item_id == item_id2
        assert cart.items[1].quantity == 3

    def test_cart_creation_with_empty_items(self):
        """Test creating a Cart entity with no items."""
        user_id = uuid4()
        cart = Cart(user_id=user_id, items=[])

        assert cart.user_id == user_id
        assert len(cart.items) == 0

    def test_cart_creation_with_single_item(self):
        """Test creating a Cart entity with one item."""
        user_id = uuid4()
        item_id = uuid4()

        cart = Cart(user_id=user_id, items=[CartItem(item_id=item_id, quantity=1)])

        assert cart.user_id == user_id
        assert len(cart.items) == 1
        assert cart.items[0].item_id == item_id
        assert cart.items[0].quantity == 1


class TestCartDomainExceptions:
    def test_insufficient_stock_error(self):
        """Test InsufficientStockError exception."""
        error = InsufficientStockError("Insufficient stock for item")
        assert str(error) == "Insufficient stock for item"
        assert isinstance(error, Exception)

    def test_invalid_cart_operation_error(self):
        """Test InvalidCartOperationError exception."""
        error = InvalidCartOperationError("Invalid cart operation")
        assert str(error) == "Invalid cart operation"
        assert isinstance(error, Exception)
