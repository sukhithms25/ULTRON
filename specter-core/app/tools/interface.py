from abc import ABC, abstractmethod
from typing import Any

class Tool(ABC):
    """
    Abstract Base Class defining the contract for executing individual workflow tasks.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Retrieves the exact string identifier of the tool.
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        Retrieves description detailing when and how to call this tool.
        """
        pass

    @abstractmethod
    def execute(self, arguments: dict) -> Any:
        """
        Invokes tool logic and returns the structured evaluation outcome.
        """
        pass
