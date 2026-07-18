from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")

class Factory(ABC, Generic[T]):
    """Abstract creator representing object factory injection contracts."""

    @abstractmethod
    def create(self, *args, **kwargs) -> T:
        """Instantiates and configures a concrete object instance."""
        pass
