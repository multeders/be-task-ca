from typing import Optional

from ...in_memory_storage import InMemoryStorage
from ..domain.entities import User
from ..domain.repositories import UserRepository


class InMemoryUserRepository(UserRepository):
    def __init__(self, storage: InMemoryStorage):
        self._storage = storage

    def save(self, user: User) -> None:
        with self._storage.lock:
            self._storage.users[user.id] = self._storage.copy_user(user)

    def find_by_email(self, email: str) -> Optional[User]:
        with self._storage.lock:
            user = next(
                (user for user in self._storage.users.values() if user.email == email),
                None,
            )
            return self._storage.copy_user(user) if user else None
