import pytest
from uuid import uuid4
from be_task_ca.user.domain.entities import User
from be_task_ca.user.domain.exceptions import (
    InvalidUserDataError,
    UserAlreadyExistsError,
)


class TestUserEntity:
    def test_user_creation_with_valid_data(self):
        """Test creating a User entity with valid data."""
        user_id = uuid4()
        user = User(
            id=user_id,
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        assert user.id == user_id
        assert user.email == "test@example.com"
        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.hashed_password == "hashed_password"
        assert user.shipping_address == "123 Main St"

    def test_user_creation_with_empty_shipping_address(self):
        """Test creating a User entity with empty shipping address."""
        user_id = uuid4()
        user = User(
            id=user_id,
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="",
        )

        assert user.shipping_address == ""

    @pytest.mark.parametrize(
        "invalid_email",
        ["", "invalid-email", "@example.com", "test@", "test.example.com"],
    )
    def test_user_creation_with_invalid_email_format(self, invalid_email):
        """Test that User entity accepts any string as email (validation should be in use case)."""
        user_id = uuid4()
        user = User(
            id=user_id,
            email=invalid_email,
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        assert user.email == invalid_email

    @pytest.mark.parametrize(
        "field,value",
        [
            ("first_name", ""),
            ("last_name", ""),
            ("hashed_password", ""),
        ],
    )
    def test_user_creation_with_empty_required_fields(self, field, value):
        """Test that User entity accepts empty strings (validation should be in use case)."""
        user_id = uuid4()
        user_data = {
            "id": user_id,
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "hashed_password": "hashed_password",
            "shipping_address": "123 Main St",
        }
        user_data[field] = value

        user = User(**user_data)
        assert getattr(user, field) == value


class TestUserDomainExceptions:
    def test_user_already_exists_error(self):
        """Test UserAlreadyExistsError exception."""
        error = UserAlreadyExistsError(
            "User with email test@example.com already exists"
        )
        assert str(error) == "User with email test@example.com already exists"
        assert isinstance(error, Exception)

    def test_invalid_user_data_error(self):
        """Test InvalidUserDataError exception."""
        error = InvalidUserDataError("Invalid user data: email is required")
        assert str(error) == "Invalid user data: email is required"
        assert isinstance(error, Exception)
