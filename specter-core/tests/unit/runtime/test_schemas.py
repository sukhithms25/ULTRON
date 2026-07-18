import pytest
from app.runtime.schemas import (
    RuntimePhase, ServiceState, RecoveryPolicy, RuntimeEventType,
    HealthMetrics, ServiceHealth, ServiceDescriptor, RuntimeEvent
)

def test_service_descriptor():
    desc = ServiceDescriptor(
        service_id="memory",
        display_name="Memory Service",
        version="0.1.0",
        dependencies=[],
        capabilities=["working_memory"],
        priority="HIGH",
        auto_start=True,
        recovery_policy=RecoveryPolicy.EXPONENTIAL_BACKOFF,
        lifecycle_state=ServiceState.CREATED
    )
    assert desc.service_id == "memory"
    assert desc.recovery_policy == RecoveryPolicy.EXPONENTIAL_BACKOFF
    assert desc.lifecycle_state == ServiceState.CREATED
