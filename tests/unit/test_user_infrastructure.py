from uuid import uuid4

from be_task_ca.in_memory_storage import InMemoryStorage
from be_task_ca.user.domain.entities import User
from be_task_ca.user.infrastructure.repositories import InMemoryUserRepository


class TestInMemoryUserRepository:
    def test_save_user(self):
        storage = InMemoryStorage()
        repo = InMemoryUserRepository(storage)
        user = User(
            id=uuid4(),
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )

        repo.save(user)

        assert storage.users[user.id] == user

    def test_find_by_email_existing_user(self):
        storage = InMemoryStorage()
        repo = InMemoryUserRepository(storage)
        user = User(
            id=uuid4(),
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            hashed_password="hashed_password",
            shipping_address="123 Main St",
        )
        repo.save(user)

        result = repo.find_by_email("test@example.com")

        assert result == user
        assert result is not user

    def test_find_by_email_non_existing_user(self):
        repo = InMemoryUserRepository(InMemoryStorage())

        result = repo.find_by_email("nonexistent@example.com")

        assert result is None
