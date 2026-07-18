from abc import ABC, abstractmethod
from typing import List

class PluginMetadata(ABC):
    """
    Contract interface for plugin descriptions and dependencies.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        pass

    @property
    @abstractmethod
    def author(self) -> str:
        pass

    @property
    @abstractmethod
    def dependencies(self) -> List[str]:
        pass

    @property
    @abstractmethod
    def permissions(self) -> List[str]:
        pass

class Plugin(ABC):
    """
    Contract interface for plugin lifecycles.
    """
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        pass

    @abstractmethod
    def load(self) -> None:
        pass

    @abstractmethod
    def initialize(self) -> None:
        pass

    @abstractmethod
    def start(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass

    @abstractmethod
    def unload(self) -> None:
        pass

class BasePlugin(Plugin):
    """
    Convenience default implementation for plugins.
    """
    def __init__(self, metadata: PluginMetadata):
        self._metadata = metadata

    @property
    def metadata(self) -> PluginMetadata:
        return self._metadata

    def load(self) -> None:
        pass

    def initialize(self) -> None:
        pass

    def start(self) -> None:
        pass

    def stop(self) -> None:
        pass

    def unload(self) -> None:
        pass
class SimplePluginMetadata(PluginMetadata):
    """
    Concrete container for plugin metadata.
    """
    def __init__(self, name: str, version: str, author: str, dependencies: List[str], permissions: List[str]):
        self._name = name
        self._version = version
        self._author = author
        self._dependencies = dependencies
        self._permissions = permissions

    @property
    def name(self) -> str: return self._name
    @property
    def version(self) -> str: return self._version
    @property
    def author(self) -> str: return self._author
    @property
    def dependencies(self) -> List[str]: return self._dependencies
    @property
    def permissions(self) -> List[str]: return self._permissions
