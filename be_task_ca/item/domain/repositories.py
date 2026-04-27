from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from .entities import Item


class ItemRepository(ABC):
    @abstractmethod
    def save(self, item: Item) -> None:
        pass

    @abstractmethod
    def find_by_id(self, item_id: UUID) -> Optional[Item]:
        pass

    @abstractmethod
    def find_all(self) -> List[Item]:
        pass
