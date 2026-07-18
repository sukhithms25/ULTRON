from abc import ABC, abstractmethod
from app.runtime.schemas import ServiceDescriptor, ServiceState, ServiceHealth
from app.runtime.exceptions import LifecycleException

# Valid state transitions configuration
VALID_TRANSITIONS = {
    ServiceState.CREATED: [ServiceState.INITIALIZING],
    ServiceState.INITIALIZING: [ServiceState.STARTING, ServiceState.FAILED],
    ServiceState.STARTING: [ServiceState.RUNNING, ServiceState.FAILED],
    ServiceState.RUNNING: [ServiceState.PAUSED, ServiceState.STOPPING, ServiceState.FAILED],
    ServiceState.PAUSED: [ServiceState.RUNNING, ServiceState.STOPPING, ServiceState.FAILED],
    ServiceState.STOPPING: [ServiceState.STOPPED, ServiceState.FAILED],
    ServiceState.STOPPED: [ServiceState.STARTING, ServiceState.INITIALIZING],
    ServiceState.FAILED: [ServiceState.RECOVERING, ServiceState.STOPPING],
    ServiceState.RECOVERING: [ServiceState.INITIALIZING, ServiceState.STARTING, ServiceState.FAILED]
}

class RuntimeService(ABC):
    """Abstract base class for all runtime coordinated system services."""

    def __init__(self, descriptor: ServiceDescriptor):
        self._descriptor = descriptor

    def descriptor(self) -> ServiceDescriptor:
        """Retrieves service metadata descriptor."""
        return self._descriptor

    def state(self) -> ServiceState:
        """Helper to get current lifecycle state."""
        return self._descriptor.lifecycle_state

    def transition_to(self, next_state: ServiceState) -> None:
        """Updates and validates the service lifecycle state."""
        current = self._descriptor.lifecycle_state
        allowed = VALID_TRANSITIONS.get(current, [])
        if next_state not in allowed:
            raise LifecycleException(
                f"Invalid state transition: Cannot move service '{self._descriptor.service_id}' from '{current.value}' to '{next_state.value}'."
            )
        self._descriptor.lifecycle_state = next_state

    @abstractmethod
    def initialize(self) -> None:
        """Initializes internal configurations and properties."""
        self.transition_to(ServiceState.INITIALIZING)

    @abstractmethod
    def start(self) -> None:
        """Starts loop sensors and listeners."""
        self.transition_to(ServiceState.STARTING)

    @abstractmethod
    def pause(self) -> None:
        """Pauses service execution processes."""
        self.transition_to(ServiceState.PAUSED)

    @abstractmethod
    def resume(self) -> None:
        """Resumes service execution processes."""
        self.transition_to(ServiceState.RUNNING)

    @abstractmethod
    def stop(self) -> None:
        """Stops active listeners and processes."""
        self.transition_to(ServiceState.STOPPING)

    @abstractmethod
    def shutdown(self) -> None:
        """Cleans up cache files and system descriptors."""
        pass

    @abstractmethod
    def health(self) -> ServiceHealth:
        """Checks resource allocations and active errors."""
        pass
