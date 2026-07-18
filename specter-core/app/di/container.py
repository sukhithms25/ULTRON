from abc import ABC, abstractmethod
from typing import Type, TypeVar, Callable, Dict, Any

T = TypeVar('T')

class Container(ABC):
    """
    Interface for the dependency injection container.
    """
    @abstractmethod
    def register(self, interface: Type[T], factory: Callable[[], T]) -> None:
        """
        Registers a factory callable that returns an instance of the interface.
        """
        pass

    @abstractmethod
    def resolve(self, interface: Type[T]) -> T:
        """
        Resolves and returns the singleton instance of the interface.
        """
        pass

class ServiceContainer(Container):
    """
    Concrete service registry container.
    """
    def __init__(self):
        self._factories: Dict[Type, Callable[[], Any]] = {}
        self._instances: Dict[Type, Any] = {}

    def register(self, interface: Type[T], factory: Callable[[], T]) -> None:
        self._factories[interface] = factory
        if interface in self._instances:
            del self._instances[interface]

    def resolve(self, interface: Type[T]) -> T:
        if interface in self._instances:
            return self._instances[interface]
            
        if interface not in self._factories:
            try:
                # Attempt to instantiate directly if concrete class
                instance = interface()
                self._instances[interface] = instance
                return instance
            except Exception as e:
                raise ValueError(
                    f"Service '{interface.__name__}' is not registered and cannot be auto-instantiated: {e}"
                )
                
        instance = self._factories[interface]()
        self._instances[interface] = instance
        return instance

# Global container instance
container = ServiceContainer()
