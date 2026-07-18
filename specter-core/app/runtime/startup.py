from typing import List
from app.runtime.exceptions import LifecycleException
from app.runtime.service_registry import ServiceRegistry
from app.runtime.schemas import ServiceState

class StartupPlan:
    """Represents the ordered list of services to initialize and start."""

    def __init__(self, service_ids: List[str]):
        self.service_ids = service_ids


class StartupRunner:
    """Executes the startup sequence steps."""

    def __init__(self, registry: ServiceRegistry):
        self.registry = registry

    def execute(self, plan: StartupPlan) -> None:
        """Runs the sequence: initialize() then start() for all services in plan."""
        # Step 1: Initialize phase for all services in sequence
        for sid in plan.service_ids:
            service = self.registry.get_service(sid)
            if service:
                try:
                    service.initialize()
                    service.transition_to(ServiceState.INITIALIZING)
                except Exception as e:
                    service.transition_to(ServiceState.FAILED)
                    raise LifecycleException(f"Initialization failed for service '{sid}': {e}")

        # Step 2: Start phase for all services in sequence
        for sid in plan.service_ids:
            service = self.registry.get_service(sid)
            if service:
                try:
                    service.start()
                    service.transition_to(ServiceState.RUNNING)
                except Exception as e:
                    service.transition_to(ServiceState.FAILED)
                    raise LifecycleException(f"Startup failed for service '{sid}': {e}")
