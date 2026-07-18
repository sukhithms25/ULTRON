import time
from app.events.schemas import (
    EventEnvelope, EventState, EventSource, EventPriority, 
    DeliveryPolicy, RetryPolicy
)
from app.events.event import SystemGenericEvent

def test_event_envelope_schemas():
    event = SystemGenericEvent(message="init")
    envelope = EventEnvelope(
        event_id="evt-1",
        event=event,
        source=EventSource.SYSTEM,
        priority=EventPriority.CRITICAL,
        state=EventState.CREATED,
        delivery_policy=DeliveryPolicy.FIRE_AND_FORGET,
        retry_policy=RetryPolicy.EXPONENTIAL_BACKOFF,
        trace_id="tr-1",
        span_id="sp-1",
        parent_span_id=None,
        timestamp=time.time(),
        correlation_id="corr-1"
    )
    
    assert envelope.event_id == "evt-1"
    assert envelope.event.event_type == "system.generic"
    assert envelope.priority == EventPriority.CRITICAL
    assert envelope.retry_policy == RetryPolicy.EXPONENTIAL_BACKOFF
    assert envelope.trace_id == "tr-1"
