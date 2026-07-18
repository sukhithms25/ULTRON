from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class RuntimePhase(str, Enum):
    """Execution phases of the global runtime coordinator."""
    BOOTSTRAPPING = "BOOTSTRAPPING"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING = "RUNNING"
    DEGRADED = "DEGRADED"
    SHUTTING_DOWN = "SHUTTING_DOWN"
    STOPPED = "STOPPED"

class ServiceState(str, Enum):
    """Discrete lifecycle states for registered subsystems."""
    CREATED = "CREATED"
    INITIALIZING = "INITIALIZING"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    STOPPING = "STOPPING"
    STOPPED = "STOPPED"
    FAILED = "FAILED"
    RECOVERING = "RECOVERING"

class RecoveryPolicy(str, Enum):
    """Procedures to execute when a service transitions to FAILED."""
    NEVER = "NEVER"
    IMMEDIATE = "IMMEDIATE"
    EXPONENTIAL_BACKOFF = "EXPONENTIAL_BACKOFF"
    MANUAL_ONLY = "MANUAL_ONLY"

class RuntimeEventType(str, Enum):
    """Standardized event topics broadcast across the event bus."""
    SERVICE_STARTED = "SERVICE_STARTED"
    SERVICE_STOPPED = "SERVICE_STOPPED"
    SERVICE_FAILED = "SERVICE_FAILED"
    HEALTH_CHANGED = "HEALTH_CHANGED"
    SENSOR_REGISTERED = "SENSOR_REGISTERED"
    PROVIDER_CONNECTED = "PROVIDER_CONNECTED"
    EXECUTION_COMPLETED = "EXECUTION_COMPLETED"

class HealthMetrics(BaseModel):
    """Dynamic performance and capacity indicators."""
    cpu_usage: float = 0.0
    memory_usage: float = 0.0
    queue_size: int = 0
    active_sessions: int = 0
    failed_providers: int = 0
    sensor_failures: int = 0

class ServiceHealth(BaseModel):
    """Dynamic health profile returned by a subsystem service."""
    status: str  # e.g., "RUNNING", "DEGRADED", "FAILED", "STOPPED"
    latency: float = 0.0
    message: str = ""
    metrics: HealthMetrics = Field(default_factory=HealthMetrics)

class ServiceDescriptor(BaseModel):
    """Declarative metadata properties defining a runtime service."""
    service_id: str
    display_name: str
    version: str
    dependencies: List[str] = Field(default_factory=list)
    capabilities: List[str] = Field(default_factory=list)
    priority: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    auto_start: bool = True
    recovery_policy: RecoveryPolicy = RecoveryPolicy.IMMEDIATE
    lifecycle_state: ServiceState = ServiceState.CREATED

class RuntimeEvent(BaseModel):
    """Structured telemetry event package published across the bus."""
    event_type: RuntimeEventType
    timestamp: float
    service_id: str
    payload: Dict[str, Any] = Field(default_factory=dict)
