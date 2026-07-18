import time
from typing import Dict, List, Callable
from app.runtime.service_registry import ServiceRegistry
from app.runtime.schemas import ServiceState

class HeartbeatMonitor:
    """Coordinates periodic service heartbeat diagnostics."""

    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        self.last_heartbeats: Dict[str, float] = {}

    def record_pulse(self, service_id: str) -> None:
        """Saves dynamic heartbeat check times."""
        self.last_heartbeats[service_id] = time.time()

    def check_all(self, max_missed_seconds: float = 30.0) -> List[str]:
        """
        Scans registered services to identify missing/failed pulses.
        Returns a list of failed service IDs.
        """
        now = time.time()
        failed_services = []
        for service in self.registry.list_services():
            sid = service.descriptor().service_id
            state = service.state()
            if state == ServiceState.RUNNING:
                last_time = self.last_heartbeats.get(sid, 0.0)
                if last_time > 0.0 and (now - last_time) > max_missed_seconds:
                    service.transition_to(ServiceState.FAILED)
                    failed_services.append(sid)
        return failed_services
