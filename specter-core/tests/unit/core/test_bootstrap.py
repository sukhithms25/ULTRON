import time
import pytest
from app.core.bootstrap import bootstrap
from app.core.configuration import SpecterConfig
from app.core.exceptions import BootException
from app.core.factory import Factory
from app.events.event_bus import EventBus
from app.runtime.orchestrator import RuntimeOrchestrator

class DummyServiceFactory(Factory[str]):
    def create(self, name: str) -> str:
        return f"Service:{name}"

def test_bootstrap_ok():
    # Run the composition root bootstrap sequence
    container, report = bootstrap()
    
    assert container.is_frozen() is True
    assert report.configuration_source == "defaults"
    assert "EventsModule" not in report.services_registered  # Module installs services, doesn't register itself
    assert "EventBus" in report.services_registered
    assert "RuntimeOrchestrator" in report.services_registered
    
    # Assert resolution is functional
    bus = container.resolve(EventBus)
    orch = container.resolve(RuntimeOrchestrator)
    assert isinstance(bus, EventBus)
    assert isinstance(orch, RuntimeOrchestrator)

def test_bootstrap_failure_diagnostics():
    # Passing an invalid configurations file path triggers failure report
    with pytest.raises(BootException) as excinfo:
        # Pass path that will crash yaml safeload
        bootstrap(config_path="tests/unit/core/invalid_path_crashed_yaml.txt")

def test_factory_creation():
    factory = DummyServiceFactory()
    res = factory.create("Test")
    assert res == "Service:Test"
