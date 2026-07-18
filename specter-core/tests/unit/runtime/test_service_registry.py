import pytest
from app.runtime.service_registry import ServiceRegistry
from app.runtime.lifecycle import RuntimeService
from app.runtime.schemas import ServiceDescriptor, ServiceHealth, HealthMetrics
from app.runtime.exceptions import DependencyException

class MockService(RuntimeService):
    def initialize(self):
        super().initialize()
    def start(self):
        super().start()
    def pause(self):
        super().pause()
    def resume(self):
        super().resume()
    def stop(self):
        super().stop()
    def shutdown(self):
        pass
    def health(self) -> ServiceHealth:
        return ServiceHealth(status="RUNNING", latency=0.1, message="OK", metrics=HealthMetrics())

def test_registry_conflicts():
    registry = ServiceRegistry()
    desc1 = ServiceDescriptor(service_id="cognition", display_name="Cognition", version="1")
    desc2 = ServiceDescriptor(service_id="cognition", display_name="Cognition Duplicate", version="1")
    
    s1 = MockService(desc1)
    s2 = MockService(desc2)
    
    registry.register(s1)
    # Registration conflict: duplicate ID raises DependencyException
    with pytest.raises(DependencyException):
        registry.register(s2)
        
    assert registry.get_service("cognition") == s1
