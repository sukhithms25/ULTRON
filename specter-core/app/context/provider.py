from abc import ABC, abstractmethod
from typing import Dict, Any

class ContextProvider(ABC):
    """
    Contract interface for collecting host system, project workspace, and environment parameters.
    """
    @abstractmethod
    def get_system_context(self) -> Dict[str, Any]:
        """
        Gathers operating system, hardware, and runtime platform values.
        """
        pass

    @abstractmethod
    def get_user_context(self) -> Dict[str, Any]:
        """
        Gathers developer active workspace paths, directory rules, and permissions.
        """
        pass

    @abstractmethod
    def refresh_context(self) -> None:
        """
        Triggers a reload profile query to update context telemetry.
        """
        pass
