import pytest
from unittest.mock import Mock

from be_task_ca.item.application.usecases import (
    CreateItemUseCase,
    GetAllItemsUseCase,
)
from be_task_ca.item.domain.entities import Item
from be_task_ca.item.domain.exceptions import InvalidItemDataError


class TestCreateItemUseCase:
    def test_create_item_success(self):
        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)

        result = usecase.execute(
            name="Test Item",
            description="A test item",
            price=29.99,
            stock_quantity=100,
        )

        assert isinstance(result, Item)
        assert result.name == "Test Item"
        assert result.description == "A test item"
        assert result.price == 29.99
        assert result.stock_quantity == 100
        mock_repo.save.assert_called_once_with(result)

    @pytest.mark.parametrize(
        "field,value,expected_error",
        [
            ("name", "", "Name is required"),
            ("price", 0, "Price must be greater than 0"),
            ("price", -10.0, "Price must be greater than 0"),
            ("stock_quantity", -1, "Stock quantity cannot be negative"),
        ],
    )
    def test_create_item_with_invalid_data_raises_error(
        self, field, value, expected_error
    ):
        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)
        kwargs = {
            "name": "Test Item",
            "description": "A test item",
            "price": 29.99,
            "stock_quantity": 100,
        }
        kwargs[field] = value

        with pytest.raises(InvalidItemDataError) as exc_info:
            usecase.execute(**kwargs)

        assert expected_error in str(exc_info.value)
        mock_repo.save.assert_not_called()

    def test_create_item_with_none_description_defaults_to_empty_string(self):
        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)

        result = usecase.execute(
            name="Test Item",
            description=None,
            price=29.99,
            stock_quantity=100,
        )

        assert result.description == ""
        mock_repo.save.assert_called_once_with(result)


class TestGetAllItemsUseCase:
    def test_get_all_items_success(self):
        mock_repo = Mock()
        expected_items = [
            Item(
                id="item-1",
                name="Item 1",
                description="Desc 1",
                price=10.0,
                stock_quantity=50,
            ),
            Item(
                id="item-2",
                name="Item 2",
                description="Desc 2",
                price=20.0,
                stock_quantity=30,
            ),
        ]
        mock_repo.find_all.return_value = expected_items
        usecase = GetAllItemsUseCase(mock_repo)

        result = usecase.execute()

        assert result == expected_items
        mock_repo.find_all.assert_called_once_with()

    def test_get_all_items_empty_list(self):
        mock_repo = Mock()
        mock_repo.find_all.return_value = []
        usecase = GetAllItemsUseCase(mock_repo)

        result = usecase.execute()

        assert result == []
        mock_repo.find_all.assert_called_once_with()
