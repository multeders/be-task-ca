import pytest
from unittest.mock import Mock
from uuid import uuid4

from be_task_ca.user.application.usecases import CreateUserUseCase
from be_task_ca.user.domain.exceptions import InvalidUserDataError


class TestUserUseCaseEdgeCases:
    def test_create_user_with_very_long_email(self):
        """Test creating user with extremely long email."""
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None

        usecase = CreateUserUseCase(mock_repo)

        long_email = "a" * 200 + "@example.com"

        result = usecase.execute(
            email=long_email,
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        assert result.email == long_email

    def test_create_user_with_unicode_characters(self):
        """Test creating user with unicode characters in name."""
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None

        usecase = CreateUserUseCase(mock_repo)

        result = usecase.execute(
            email="test@example.com",
            first_name="José",
            last_name="Müller",
            hashed_password="hashed_password",
            shipping_address="123 Straße",
        )

        assert result.first_name == "José"
        assert result.last_name == "Müller"
        assert result.shipping_address == "123 Straße"

    def test_create_user_with_special_characters_in_email(self):
        """Test creating user with special characters in email local part."""
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None

        usecase = CreateUserUseCase(mock_repo)

        # Email with special characters that are valid
        special_email = "test.user+tag@example.com"

        result = usecase.execute(
            email=special_email,
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        assert result.email == special_email

    def test_create_user_email_validation_edge_cases(self):
        """Test email validation with edge cases."""
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None

        usecase = CreateUserUseCase(mock_repo)

        # These should all fail validation
        invalid_emails = [
            "plainaddress",
            "@example.com",
            "test@",
            "test..test@example.com",
            "test @example.com",
            "test@example..com",
        ]

        for invalid_email in invalid_emails:
            with pytest.raises(InvalidUserDataError):
                usecase.execute(
                    email=invalid_email,
                    first_name="John",
                    last_name="Doe",
                    hashed_password="hashed_password",
                    shipping_address="123 Main St",
                )


class TestItemUseCaseEdgeCases:
    def test_create_item_with_zero_price(self):
        """Test that zero price is rejected."""
        from be_task_ca.item.application.usecases import CreateItemUseCase
        from be_task_ca.item.domain.exceptions import InvalidItemDataError

        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)

        with pytest.raises(InvalidItemDataError) as exc_info:
            usecase.execute(
                name="Test Item",
                description="A test item",
                price=0.0,
                stock_quantity=100,
            )

        assert "greater than 0" in str(exc_info.value)

    def test_create_item_with_very_high_price(self):
        """Test creating item with very high price."""
        from be_task_ca.item.application.usecases import CreateItemUseCase

        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)

        result = usecase.execute(
            name="Expensive Item",
            description="Very expensive",
            price=999999.99,
            stock_quantity=1,
        )

        assert result.price == 999999.99

    def test_create_item_with_zero_stock(self):
        """Test creating item with zero stock (should be allowed)."""
        from be_task_ca.item.application.usecases import CreateItemUseCase

        mock_repo = Mock()
        usecase = CreateItemUseCase(mock_repo)

        result = usecase.execute(
            name="Out of Stock Item",
            description="Currently unavailable",
            price=29.99,
            stock_quantity=0,
        )

        assert result.stock_quantity == 0


class TestCartUseCaseEdgeCases:
    def test_add_item_to_cart_with_max_quantity(self):
        """Test adding maximum reasonable quantity to cart."""
        from be_task_ca.cart.application.usecases import AddItemToCartUseCase

        mock_cart_repo = Mock()
        mock_inventory = Mock()

        mock_cart_repo.find_by_user_id.return_value = None
        mock_inventory.has_available_stock.return_value = True

        usecase = AddItemToCartUseCase(mock_cart_repo, mock_inventory)
        user_id = uuid4()
        item_id = uuid4()

        result = usecase.execute(user_id, item_id, 999)

        assert len(result.items) == 1
        assert result.items[0].quantity == 999

    def test_cart_operations_with_nonexistent_user(self):
        """Test cart operations when user doesn't exist."""
        from be_task_ca.cart.application.usecases import GetCartUseCase

        mock_cart_repo = Mock()
        mock_cart_repo.find_by_user_id.return_value = None

        usecase = GetCartUseCase(mock_cart_repo)
        user_id = uuid4()

        result = usecase.execute(user_id)

        # Should return empty cart for nonexistent user
        assert result.user_id == user_id
        assert len(result.items) == 0
