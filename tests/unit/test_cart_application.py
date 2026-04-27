import pytest
from unittest.mock import Mock
from uuid import uuid4

from be_task_ca.cart.application.usecases import (
    AddItemToCartUseCase,
    GetCartUseCase,
)
from be_task_ca.cart.domain.entities import Cart, CartItem
from be_task_ca.cart.domain.exceptions import (
    InsufficientStockError,
    InvalidCartOperationError,
)


class TestAddItemToCartUseCase:
    def test_add_item_to_new_cart(self):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        mock_cart_repo.find_by_user_id.return_value = None
        mock_inventory.has_available_stock.return_value = True
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)
        user_id = uuid4()
        item_id = uuid4()

        result = usecase.execute(user_id, item_id, 3)

        assert result == Cart(user_id=user_id, items=[CartItem(item_id, 3)])
        mock_inventory.has_available_stock.assert_called_once_with(item_id, 3)
        mock_cart_repo.find_by_user_id.assert_called_once_with(user_id)
        mock_cart_repo.save_cart.assert_called_once_with(result)

    def test_add_new_item_to_existing_cart(self):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        user_id = uuid4()
        existing_item_id = uuid4()
        new_item_id = uuid4()
        existing_cart = Cart(
            user_id=user_id,
            items=[CartItem(item_id=existing_item_id, quantity=2)],
        )
        mock_cart_repo.find_by_user_id.return_value = existing_cart
        mock_inventory.has_available_stock.return_value = True
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)

        result = usecase.execute(user_id, new_item_id, 5)

        assert result.items == [
            CartItem(item_id=existing_item_id, quantity=2),
            CartItem(item_id=new_item_id, quantity=5),
        ]
        mock_cart_repo.save_cart.assert_called_once_with(result)

    def test_add_existing_item_increases_quantity(self):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        user_id = uuid4()
        item_id = uuid4()
        existing_cart = Cart(
            user_id=user_id,
            items=[CartItem(item_id=item_id, quantity=2)],
        )
        mock_cart_repo.find_by_user_id.return_value = existing_cart
        mock_inventory.has_available_stock.return_value = True
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)

        result = usecase.execute(user_id, item_id, 3)

        assert result.items == [CartItem(item_id=item_id, quantity=5)]
        assert mock_inventory.has_available_stock.call_count == 2
        mock_inventory.has_available_stock.assert_any_call(item_id, 3)
        mock_inventory.has_available_stock.assert_any_call(item_id, 5)
        mock_cart_repo.save_cart.assert_called_once_with(result)

    @pytest.mark.parametrize("invalid_quantity", [0, -1, -5])
    def test_invalid_quantity_raises_error(self, invalid_quantity):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)

        with pytest.raises(InvalidCartOperationError):
            usecase.execute(uuid4(), uuid4(), invalid_quantity)

        mock_cart_repo.find_by_user_id.assert_not_called()
        mock_inventory.has_available_stock.assert_not_called()
        mock_cart_repo.save_cart.assert_not_called()

    def test_insufficient_stock_raises_error(self):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        mock_inventory.has_available_stock.return_value = False
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)
        item_id = uuid4()

        with pytest.raises(InsufficientStockError):
            usecase.execute(uuid4(), item_id, 10)

        mock_inventory.has_available_stock.assert_called_once_with(item_id, 10)
        mock_cart_repo.find_by_user_id.assert_not_called()
        mock_cart_repo.save_cart.assert_not_called()

    def test_insufficient_stock_for_total_quantity_raises_error(self):
        mock_cart_repo = Mock()
        mock_inventory = Mock()
        user_id = uuid4()
        item_id = uuid4()
        existing_cart = Cart(
            user_id=user_id,
            items=[CartItem(item_id=item_id, quantity=5)],
        )
        mock_cart_repo.find_by_user_id.return_value = existing_cart
        mock_inventory.has_available_stock.side_effect = [True, False]
        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)

        with pytest.raises(InsufficientStockError):
            usecase.execute(user_id, item_id, 10)

        assert mock_inventory.has_available_stock.call_count == 2
        mock_cart_repo.save_cart.assert_not_called()


class TestGetCartUseCase:
    def test_get_existing_cart(self):
        mock_cart_repo = Mock()
        user_id = uuid4()
        expected_cart = Cart(
            user_id=user_id,
            items=[CartItem(item_id=uuid4(), quantity=2)],
        )
        mock_cart_repo.find_by_user_id.return_value = expected_cart
        usecase = GetCartUseCase(mock_cart_repo)

        result = usecase.execute(user_id)

        assert result == expected_cart
        mock_cart_repo.find_by_user_id.assert_called_once_with(user_id)

    def test_get_missing_cart_returns_empty_cart(self):
        mock_cart_repo = Mock()
        mock_cart_repo.find_by_user_id.return_value = None
        usecase = GetCartUseCase(mock_cart_repo)
        user_id = uuid4()

        result = usecase.execute(user_id)

        assert result == Cart(user_id=user_id, items=[])
        mock_cart_repo.find_by_user_id.assert_called_once_with(user_id)
