import pytest
from unittest.mock import Mock

from be_task_ca.user.application.usecases import CreateUserUseCase
from be_task_ca.user.domain.entities import User
from be_task_ca.user.domain.exceptions import (
    InvalidUserDataError,
    UserAlreadyExistsError,
)


class TestCreateUserUseCase:
    def test_create_user_success(self):
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None
        usecase = CreateUserUseCase(mock_repo)

        result = usecase.execute(
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        assert isinstance(result, User)
        assert result.email == "test@example.com"
        assert result.first_name == "John"
        assert result.last_name == "Doe"
        assert result.hashed_password == "hashed_password"
        assert result.shipping_address == "123 Main St"
        mock_repo.find_by_email.assert_called_once_with("test@example.com")
        mock_repo.save.assert_called_once_with(result)

    def test_create_user_with_existing_email_raises_error(self, sample_user):
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = sample_user
        usecase = CreateUserUseCase(mock_repo)

        with pytest.raises(UserAlreadyExistsError):
            usecase.execute(
                email=sample_user.email,
                first_name="John",
                last_name="Doe",
                hashed_password="hashed_password",
                shipping_address="123 Main St",
            )

        mock_repo.save.assert_not_called()

    @pytest.mark.parametrize(
        "email,expected_error",
        [
            ("", "Email is required"),
            ("invalid-email", "Invalid email format"),
            ("test@", "Invalid email format"),
            ("@example.com", "Invalid email format"),
        ],
    )
    def test_create_user_with_invalid_email_raises_error(self, email, expected_error):
        mock_repo = Mock()
        usecase = CreateUserUseCase(mock_repo)

        with pytest.raises(InvalidUserDataError) as exc_info:
            usecase.execute(
                email=email,
                first_name="John",
                last_name="Doe",
                hashed_password="hashed_password",
                shipping_address="123 Main St",
            )

        assert expected_error in str(exc_info.value)
        mock_repo.find_by_email.assert_not_called()
        mock_repo.save.assert_not_called()

    @pytest.mark.parametrize(
        "field,value,expected_error",
        [
            ("first_name", "", "First name is required"),
            ("last_name", "", "Last name is required"),
            ("hashed_password", "", "Password is required"),
        ],
    )
    def test_create_user_with_empty_required_fields_raises_error(
        self, field, value, expected_error
    ):
        mock_repo = Mock()
        usecase = CreateUserUseCase(mock_repo)
        kwargs = {
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "hashed_password": "hashed_password",
            "shipping_address": "123 Main St",
        }
        kwargs[field] = value

        with pytest.raises(InvalidUserDataError) as exc_info:
            usecase.execute(**kwargs)

        assert expected_error in str(exc_info.value)
        mock_repo.find_by_email.assert_not_called()
        mock_repo.save.assert_not_called()

    def test_create_user_with_none_shipping_address_defaults_to_empty_string(self):
        mock_repo = Mock()
        mock_repo.find_by_email.return_value = None
        usecase = CreateUserUseCase(mock_repo)

        result = usecase.execute(
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address=None,
        )

        assert result.shipping_address == ""
