import time
from typing import Dict, Any
from app.runtime.service_registry import ServiceRegistry
from app.runtime.schemas import ServiceHealth, HealthMetrics

class HealthMonitor:
    """Aggregates resource logs and system performance metrics."""

    def __init__(self, registry: ServiceRegistry):
        self.registry = registry

    def collect_global_health(self) -> Dict[str, ServiceHealth]:
        """Scans all registered services and compiles health profiles."""
        health_report = {}
        for service in self.registry.list_services():
            sid = service.descriptor().service_id
            try:
                health_report[sid] = service.health()
            except Exception as e:
                # Fallback report for failed health checks
                health_report[sid] = ServiceHealth(
                    status="FAILED",
                    latency=99.9,
                    message=f"Health scan crashed: {e}",
                    metrics=HealthMetrics()
                )
        return health_report
