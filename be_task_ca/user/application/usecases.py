import re
from uuid import uuid4

from ..domain.entities import User
from ..domain.repositories import UserRepository
from ..domain.exceptions import UserAlreadyExistsError, InvalidUserDataError


class CreateUserUseCase:
    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    def execute(
        self,
        email: str,
        first_name: str,
        last_name: str,
        hashed_password: str,
        shipping_address: str,
    ) -> User:
        # Validate required fields
        if not email:
            raise InvalidUserDataError("Email is required")
        if not first_name:
            raise InvalidUserDataError("First name is required")
        if not last_name:
            raise InvalidUserDataError("Last name is required")
        if not hashed_password:
            raise InvalidUserDataError("Password is required")

        # Validate email format
        if not self._is_valid_email(email):
            raise InvalidUserDataError("Invalid email format")

        # Check for existing user
        existing = self._user_repo.find_by_email(email)
        if existing:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        # Handle None shipping_address
        if shipping_address is None:
            shipping_address = ""

        user = User(
            id=uuid4(),
            email=email,
            first_name=first_name,
            last_name=last_name,
            hashed_password=hashed_password,
            shipping_address=shipping_address,
        )
        self._user_repo.save(user)
        return user

    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation using regex."""
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, email):
            return False
        # Additional checks for common invalid patterns
        if ".." in email:
            return False
        if email.startswith(".") or email.endswith("."):
            return False
        return True
