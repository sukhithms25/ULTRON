from abc import ABC, abstractmethod
from typing import Dict, Any

class ResourceManager(ABC):
    """
    Contract interface for allocating and tracking system hardware resource loads.
    """
    @abstractmethod
    def get_utilization(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def allocate_resource(self, name: str, amount: float) -> bool:
        pass

    @abstractmethod
    def release_resource(self, name: str, amount: float) -> None:
        pass

class HostResourceManager(ResourceManager):
    """
    Manager tracking running resources in the sandbox.
    """
    def __init__(self):
        self._limits = {"CPU": 100.0, "RAM": 16.0, "GPU": 100.0, "browsers": 3}
        self._allocated = {"CPU": 0.0, "RAM": 0.0, "GPU": 0.0, "browsers": 0}

    def get_utilization(self) -> Dict[str, Any]:
        return {
            "limits": self._limits,
            "allocated": self._allocated,
            "available": {k: self._limits[k] - self._allocated[k] for k in self._limits}
        }

    def allocate_resource(self, name: str, amount: float) -> bool:
        if name not in self._limits:
            return False
        if self._allocated[name] + amount <= self._limits[name]:
            self._allocated[name] += amount
            return True
        return False

    def release_resource(self, name: str, amount: float) -> None:
        if name in self._allocated:
            self._allocated[name] = max(0.0, self._allocated[name] - amount)
