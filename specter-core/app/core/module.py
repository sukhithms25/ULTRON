from abc import ABC, abstractmethod

class Module(ABC):
    """Abstract installer binding subsystem-specific registrations to a DI container."""

    @abstractmethod
    def install(self, container) -> None:
        """Installs registrations and bindings onto the DI Container."""
        pass
