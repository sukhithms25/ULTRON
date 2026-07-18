from abc import ABC, abstractmethod
from typing import Optional, List
from app.memory.schemas import MemoryRecord, MemoryQuery, MemoryPolicy

class MemoryStore(ABC):
    """Unified interface contract representing all memory storage backend partitions."""

    @abstractmethod
    def put(self, record: MemoryRecord) -> None:
        """Saves or updates a MemoryRecord in the store."""
        pass

    @abstractmethod
    def get(self, record_id: str) -> Optional[MemoryRecord]:
        """Retrieves a single MemoryRecord by ID."""
        pass

    @abstractmethod
    def delete(self, record_id: str) -> None:
        """Removes a MemoryRecord from the store."""
        pass

    @abstractmethod
    def query(self, query: MemoryQuery) -> List[MemoryRecord]:
        """Queries memory records using metadata constraints."""
        pass

    @abstractmethod
    def compact(self, policy: MemoryPolicy) -> None:
        """Prunes expired or low-importance records using retention rules."""
        pass
