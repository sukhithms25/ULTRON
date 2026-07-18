from typing import Dict, Tuple, Callable, List
from app.kernel.schemas import ResourceDescriptor
from app.kernel.exceptions import ResourceConflictException, ResourceNotFoundException

class ResourceManager:
    """Manages active file handles, sub-processes, or threads with automatic release callback hooks."""

    def __init__(self):
        # Maps resource_id -> (ResourceDescriptor, release_callback)
        self._resources: Dict[str, Tuple[ResourceDescriptor, Callable[[], None]]] = {}

    def register_resource(self, descriptor: ResourceDescriptor, release_callback: Callable[[], None]) -> None:
        """Saves system resource descriptor and corresponding disposal callback."""
        if descriptor.resource_id in self._resources:
            raise ResourceConflictException(f"Resource with identifier '{descriptor.resource_id}' is already registered.")
        self._resources[descriptor.resource_id] = (descriptor, release_callback)

    def release_resource(self, resource_id: str) -> None:
        """Triggers disposal callback of a specific registered resource."""
        if resource_id not in self._resources:
            raise ResourceNotFoundException(f"No resource found with identifier '{resource_id}'.")
        _, callback = self._resources[resource_id]
        try:
            callback()
        except Exception:
            pass
        del self._resources[resource_id]

    def release_all(self) -> None:
        """Sequentially triggers release callbacks on all active resources during shutdown."""
        # Copy keys to avoid mutation during iteration
        for r_id in list(self._resources.keys()):
            self.release_resource(r_id)

    def get_resource(self, resource_id: str) -> ResourceDescriptor:
        """Exposes metadata descriptor of registered resource."""
        if resource_id not in self._resources:
            raise ResourceNotFoundException(f"No resource found with identifier '{resource_id}'.")
        desc, _ = self._resources[resource_id]
        return desc

    def list_resources(self) -> List[ResourceDescriptor]:
        """Lists active descriptors."""
        return [desc for desc, _ in self._resources.values()]
