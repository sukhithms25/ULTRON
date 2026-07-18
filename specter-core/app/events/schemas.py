from abc import ABC
from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class EventPriority(int, Enum):
    """Priority levels directing dispatch queue execution order."""
    CRITICAL = 1
    HIGH = 2
    NORMAL = 3
    LOW = 4
    BACKGROUND = 5

class EventState(str, Enum):
    """The current lifecycle phase of a published event."""
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    DISPATCHING = "DISPATCHING"
    HANDLING = "HANDLING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    DEAD_LETTERED = "DEAD_LETTERED"

class EventSource(str, Enum):
    """Subsystems that can generate event notifications."""
    RUNTIME = "RUNTIME"
    PERCEPTION = "PERCEPTION"
    MEMORY = "MEMORY"
    COGNITIVE = "COGNITIVE"
    EXECUTIVE = "EXECUTIVE"
    TOOLS = "TOOLS"
    SYSTEM = "SYSTEM"

class DeliveryPolicy(str, Enum):
    """Guarantees demanded during dispatch routing."""
    FIRE_AND_FORGET = "FIRE_AND_FORGET"
    AT_LEAST_ONCE = "AT_LEAST_ONCE"
    EXACTLY_ONCE = "EXACTLY_ONCE"
    BEST_EFFORT = "BEST_EFFORT"

class RetryPolicy(str, Enum):
    """Rules deciding handler execution retries on failure."""
    NONE = "NONE"
    FIXED = "FIXED"
    EXPONENTIAL_BACKOFF = "EXPONENTIAL_BACKOFF"
    MANUAL = "MANUAL"

class Event(ABC, BaseModel):
    """Abstract payload representing the core event data."""
    event_type: str

class EventEnvelope(BaseModel):
    """Routing envelope wrapping an Event."""
    event_id: str
    event: Event
    source: EventSource
    priority: EventPriority = EventPriority.NORMAL
    state: EventState = EventState.CREATED
    delivery_policy: DeliveryPolicy = DeliveryPolicy.FIRE_AND_FORGET
    retry_policy: RetryPolicy = RetryPolicy.NONE
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    timestamp: float
    correlation_id: str
    causation_id: Optional[str] = None
    payload: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
