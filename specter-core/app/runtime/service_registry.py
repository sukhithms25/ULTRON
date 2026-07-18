from typing import Dict, List, Optional
from app.runtime.lifecycle import RuntimeService
from app.runtime.schemas import ServiceDescriptor
from app.runtime.exceptions import DependencyException

class ServiceRegistry:
    """Stores service descriptors and handles subsystem registration conflict checking."""

    def __init__(self):
        self._services: Dict[str, RuntimeService] = {}

    def register(self, service: RuntimeService) -> None:
        """Registers a service instance."""
        desc = service.descriptor()
        service_id = desc.service_id
        if service_id in self._services:
            raise DependencyException(f"Service registration conflict: ID '{service_id}' already registered.")
        self._services[service_id] = service

    def unregister(self, service_id: str) -> None:
        """Removes a service from registration cache."""
        if service_id in self._services:
            self._services.pop(service_id)

    def get_service(self, service_id: str) -> Optional[RuntimeService]:
        """Retrieves service instance by ID."""
        return self._services.get(service_id)

    def list_services(self) -> List[RuntimeService]:
        """Returns all registered services."""
        return list(self._services.values())

    def list_descriptors(self) -> List[ServiceDescriptor]:
        """Exposes declarative service metadata records."""
        return [s.descriptor() for s in self._services.values()]
