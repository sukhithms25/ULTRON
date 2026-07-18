import pytest
from app.runtime.lifecycle import RuntimeService
from app.runtime.schemas import ServiceDescriptor, ServiceState, ServiceHealth, HealthMetrics
from app.runtime.exceptions import LifecycleException

class SimpleService(RuntimeService):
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

def test_service_lifecycle_valid():
    desc = ServiceDescriptor(service_id="test", display_name="Test", version="1")
    service = SimpleService(desc)
    assert service.state() == ServiceState.CREATED
    
    # CREATED -> INITIALIZING
    service.initialize()
    assert service.state() == ServiceState.INITIALIZING
    
    # INITIALIZING -> STARTING
    service.start()
    assert service.state() == ServiceState.STARTING
    
    # STARTING -> RUNNING
    service.transition_to(ServiceState.RUNNING)
    assert service.state() == ServiceState.RUNNING

def test_service_lifecycle_invalid():
    desc = ServiceDescriptor(service_id="test", display_name="Test", version="1")
    service = SimpleService(desc)
    
    # Cannot move CREATED -> RUNNING directly
    with pytest.raises(LifecycleException):
        service.transition_to(ServiceState.RUNNING)
        
    service.initialize()
    service.start()
    service.transition_to(ServiceState.RUNNING)
    
    # Cannot move RUNNING -> INITIALIZING directly
    with pytest.raises(LifecycleException):
        service.transition_to(ServiceState.INITIALIZING)
