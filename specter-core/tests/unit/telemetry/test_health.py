import pytest
from app.telemetry.health import HealthMonitor, REQUIRED_SUBSYSTEMS
from app.telemetry.schemas import HealthStatus


def test_healthy_probe():
    monitor = HealthMonitor()
    monitor.register("kernel", lambda: HealthStatus.HEALTHY)
    report = monitor.check("kernel")
    assert report.status == HealthStatus.HEALTHY


def test_degraded_probe():
    monitor = HealthMonitor()
    monitor.register("memory", lambda: HealthStatus.DEGRADED)
    report = monitor.check("memory")
    assert report.status == HealthStatus.DEGRADED


def test_unhealthy_probe():
    monitor = HealthMonitor()
    monitor.register("tools", lambda: HealthStatus.UNHEALTHY)
    report = monitor.check("tools")
    assert report.status == HealthStatus.UNHEALTHY


def test_unknown_when_no_probe_registered():
    monitor = HealthMonitor()
    report = monitor.check("unknown_subsystem")
    assert report.status == HealthStatus.UNKNOWN


def test_exception_in_probe_returns_unhealthy():
    monitor = HealthMonitor()
    def bad_probe():
        raise RuntimeError("probe crashed")
    monitor.register("events", bad_probe)
    report = monitor.check("events")
    assert report.status == HealthStatus.UNHEALTHY
    assert "probe crashed" in report.message


def test_register_static():
    monitor = HealthMonitor()
    monitor.register_static("runtime", HealthStatus.HEALTHY)
    report = monitor.check("runtime")
    assert report.status == HealthStatus.HEALTHY


def test_check_all_returns_all_probes():
    monitor = HealthMonitor()
    monitor.register("a", lambda: HealthStatus.HEALTHY)
    monitor.register("b", lambda: HealthStatus.HEALTHY)
    reports = monitor.check_all()
    assert "a" in reports
    assert "b" in reports


def test_overall_healthy_when_all_healthy():
    monitor = HealthMonitor()
    for name in ["kernel", "runtime", "events"]:
        monitor.register(name, lambda: HealthStatus.HEALTHY)
    assert monitor.overall_status() == HealthStatus.HEALTHY


def test_overall_degraded_when_one_degraded():
    monitor = HealthMonitor()
    monitor.register("a", lambda: HealthStatus.HEALTHY)
    monitor.register("b", lambda: HealthStatus.DEGRADED)
    assert monitor.overall_status() == HealthStatus.DEGRADED


def test_overall_unhealthy_when_one_unhealthy():
    monitor = HealthMonitor()
    monitor.register("a", lambda: HealthStatus.HEALTHY)
    monitor.register("b", lambda: HealthStatus.UNHEALTHY)
    assert monitor.overall_status() == HealthStatus.UNHEALTHY


def test_overall_unknown_when_no_probes():
    monitor = HealthMonitor()
    assert monitor.overall_status() == HealthStatus.UNKNOWN


def test_report_structure():
    monitor = HealthMonitor()
    monitor.register("kernel", lambda: HealthStatus.HEALTHY)
    rep = monitor.report()
    assert "overall" in rep
    assert "subsystems" in rep
    assert "kernel" in rep["subsystems"]


def test_required_subsystems_list():
    assert "kernel" in REQUIRED_SUBSYSTEMS
    assert "runtime" in REQUIRED_SUBSYSTEMS
    assert "memory" in REQUIRED_SUBSYSTEMS
    assert len(REQUIRED_SUBSYSTEMS) == 8
