from abc import ABC, abstractmethod
from typing import Any, List

class MemoryProvider(ABC):
    """
    Contract interface for caching, indexing, and retrieving agent context memory.
    """
    @abstractmethod
    def store(self, key: str, value: Any, metadata: dict = None) -> None:
        """
        Stores a record or concept in database memory.
        """
        pass

    @abstractmethod
    def retrieve(self, key: str) -> Any:
        """
        Retrieves a record by its unique identifier.
        """
        pass

    @abstractmethod
    def search(self, query: str, limit: int = 5) -> List[Any]:
        """
        Searches memory using semantic/keyword index filters.
        """
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """
        Deletes a record from database memory.
        """
        pass

    @abstractmethod
    def update(self, key: str, value: Any, metadata: dict = None) -> bool:
        """
        Updates an existing record.
        """
        pass

    @abstractmethod
    def summarize(self) -> str:
        """
        Generates a summary overview of the current agent context memory.
        """
        pass
