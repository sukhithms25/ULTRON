from typing import List
from app.runtime.exceptions import LifecycleException
from app.runtime.service_registry import ServiceRegistry
from app.runtime.schemas import ServiceState

class ShutdownPlan:
    """Represents the ordered list of services to stop and clean up."""

    def __init__(self, service_ids: List[str]):
        self.service_ids = service_ids


class ShutdownRunner:
    """Executes the shutdown sequence steps."""

    def __init__(self, registry: ServiceRegistry):
        self.registry = registry

    def execute(self, plan: ShutdownPlan) -> None:
        """Runs the sequence: stop() then shutdown() for all services in plan."""
        # Shutdown is executed in reverse startup order (leaves last)
        for sid in plan.service_ids:
            service = self.registry.get_service(sid)
            if service:
                try:
                    if service.state() in [ServiceState.RUNNING, ServiceState.PAUSED]:
                        service.stop()
                        service.transition_to(ServiceState.STOPPED)
                    service.shutdown()
                except Exception as e:
                    service.transition_to(ServiceState.FAILED)
                    raise LifecycleException(f"Shutdown failed for service '{sid}': {e}")
