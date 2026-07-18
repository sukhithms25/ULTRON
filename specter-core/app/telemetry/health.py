import time
from typing import Any, Callable, Dict, List, Optional
from app.telemetry.schemas import HealthReport, HealthStatus
from app.telemetry.exceptions import HealthException

# Required subsystems that must be monitored
REQUIRED_SUBSYSTEMS = [
    "kernel",
    "runtime",
    "events",
    "memory",
    "perception",
    "cognitive",
    "executive",
    "tools",
]


class HealthMonitor:
    """
    Aggregates health status across all Specter subsystems.

    Each subsystem registers a health-check callable that returns HealthStatus.
    The monitor can be polled for individual or aggregate status.
    """

    def __init__(self) -> None:
        self._probes: Dict[str, Callable[[], HealthStatus]] = {}
        self._last_reports: Dict[str, HealthReport] = {}

    # ── Registration ───────────────────────────────────────────────────────────

    def register(self, subsystem: str, probe: Callable[[], HealthStatus]) -> None:
        """
        Registers a health probe for a named subsystem.

        Args:
            subsystem: Unique subsystem name (e.g. "memory", "kernel").
            probe:     Callable that returns a HealthStatus when invoked.
        """
        self._probes[subsystem] = probe

    def register_static(self, subsystem: str, status: HealthStatus, message: Optional[str] = None) -> None:
        """Convenience: registers a static (constant) health status."""
        self.register(subsystem, lambda: status)

    # ── Checking ───────────────────────────────────────────────────────────────

    def check(self, subsystem: str) -> HealthReport:
        """Runs the probe for one subsystem and returns its report."""
        if subsystem not in self._probes:
            return HealthReport(
                subsystem=subsystem,
                status=HealthStatus.UNKNOWN,
                timestamp=time.time(),
                message="No probe registered.",
            )
        try:
            status = self._probes[subsystem]()
        except Exception as exc:
            status = HealthStatus.UNHEALTHY
            report = HealthReport(
                subsystem=subsystem,
                status=status,
                timestamp=time.time(),
                message=f"Health probe raised exception: {exc}",
            )
            self._last_reports[subsystem] = report
            return report

        report = HealthReport(
            subsystem=subsystem,
            status=status,
            timestamp=time.time(),
        )
        self._last_reports[subsystem] = report
        return report

    def check_all(self) -> Dict[str, HealthReport]:
        """Runs all registered probes and returns a dict of reports."""
        return {name: self.check(name) for name in self._probes}

    # ── Aggregate ──────────────────────────────────────────────────────────────

    def overall_status(self) -> HealthStatus:
        """
        Computes the aggregate platform health:
          - Any UNHEALTHY → UNHEALTHY
          - Any DEGRADED  → DEGRADED
          - All HEALTHY   → HEALTHY
          - Otherwise     → UNKNOWN
        """
        reports = self.check_all()
        if not reports:
            return HealthStatus.UNKNOWN
        statuses = {r.status for r in reports.values()}
        if HealthStatus.UNHEALTHY in statuses:
            return HealthStatus.UNHEALTHY
        if HealthStatus.DEGRADED in statuses:
            return HealthStatus.DEGRADED
        if all(s == HealthStatus.HEALTHY for s in statuses):
            return HealthStatus.HEALTHY
        return HealthStatus.UNKNOWN

    def report(self) -> Dict[str, Any]:
        """Returns a serializable overall health summary."""
        reports = self.check_all()
        return {
            "overall": self.overall_status().value,
            "subsystems": {
                name: {
                    "status": r.status.value,
                    "message": r.message,
                    "timestamp": r.timestamp,
                }
                for name, r in reports.items()
            },
        }

    def registered_subsystems(self) -> List[str]:
        return list(self._probes.keys())
