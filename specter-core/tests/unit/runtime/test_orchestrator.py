import pytest
from app.runtime.orchestrator import RuntimeOrchestrator, RuntimeEventBus
from app.runtime.service_registry import ServiceRegistry
from app.runtime.lifecycle import RuntimeService
from app.runtime.schemas import (
    ServiceDescriptor, ServiceState, ServiceHealth, HealthMetrics, 
    RuntimePhase, RuntimeEventType, RecoveryPolicy
)
from app.runtime.exceptions import LifecycleException

class DummyService(RuntimeService):
    def __init__(self, descriptor):
        super().__init__(descriptor)
        self.init_calls = 0
        self.start_calls = 0
        
    def initialize(self):
        super().initialize()
        self.init_calls += 1
        
    def start(self):
        super().start()
        self.start_calls += 1
        
    def pause(self):
        super().pause()
        
    def resume(self):
        super().resume()
        
    def stop(self):
        super().stop()
        
    def shutdown(self):
        pass
        
    def health(self) -> ServiceHealth:
        return ServiceHealth(
            status="RUNNING", 
            latency=0.01, 
            message="OK", 
            metrics=HealthMetrics(cpu_usage=1.5)
        )

def test_orchestrator_bootstrap_to_run():
    registry = ServiceRegistry()
    
    desc_mem = ServiceDescriptor(service_id="memory", display_name="Memory", version="1", dependencies=[])
    desc_cog = ServiceDescriptor(service_id="cognition", display_name="Cognition", version="1", dependencies=["memory"])
    
    mem = DummyService(desc_mem)
    cog = DummyService(desc_cog)
    
    registry.register(mem)
    registry.register(cog)
    
    orchestrator = RuntimeOrchestrator(registry)
    
    # 1. Bootstrap
    orchestrator.bootstrap()
    assert orchestrator.phase == RuntimePhase.BOOTSTRAPPING
    
    # 2. Init & Start
    orchestrator.start()
    assert orchestrator.phase == RuntimePhase.RUNNING
    assert mem.init_calls == 1
    assert mem.start_calls == 1
    assert mem.state() == ServiceState.RUNNING
    assert cog.state() == ServiceState.RUNNING
    
    # 3. Health & Heartbeat
    health_report = orchestrator.health.collect_global_health()
    assert health_report["memory"].status == "RUNNING"
    assert health_report["memory"].metrics.cpu_usage == 1.5
    
    # 4. Stop
    orchestrator.stop()
    assert orchestrator.phase == RuntimePhase.STOPPED
    assert mem.state() == ServiceState.STOPPED
    assert cog.state() == ServiceState.STOPPED

def test_orchestrator_event_emission():
    registry = ServiceRegistry()
    desc = ServiceDescriptor(service_id="mem", display_name="Mem", version="1")
    mem = DummyService(desc)
    registry.register(mem)
    
    orchestrator = RuntimeOrchestrator(registry)
    
    events_collected = []
    orchestrator.bus.subscribe(lambda ev: events_collected.append(ev))
    
    orchestrator.start()
    
    # Asserting that start() triggers events
    assert len(events_collected) > 0
    assert any(ev.event_type == RuntimeEventType.SERVICE_STARTED for ev in events_collected)

def test_orchestrator_recovery_immediate():
    class CrashingService(DummyService):
        def start(self):
            super().start()
            # Simulate a crash in startup
            raise RuntimeError("Hardware crash")

    registry = ServiceRegistry()
    desc = ServiceDescriptor(
        service_id="crash_service", 
        display_name="Crash", 
        version="1",
        recovery_policy=RecoveryPolicy.IMMEDIATE
    )
    service = CrashingService(desc)
    registry.register(service)
    
    orchestrator = RuntimeOrchestrator(registry)
    
    events_collected = []
    orchestrator.bus.subscribe(lambda ev: events_collected.append(ev))

    # Calling start should crash, move to recovering, fail again, and raise LifecycleException
    with pytest.raises(LifecycleException):
        orchestrator.start()
        
    assert service.state() == ServiceState.FAILED
    assert any(ev.event_type == RuntimeEventType.SERVICE_FAILED for ev in events_collected)
