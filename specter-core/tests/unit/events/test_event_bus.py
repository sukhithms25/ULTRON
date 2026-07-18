import time
import pytest
from app.events.event_bus import EventBus
from app.events.schemas import (
    EventEnvelope, EventSource, DeliveryPolicy, EventPriority, RetryPolicy
)
from app.events.event import SystemGenericEvent
from app.events.filters import SubscriptionFilter
from app.events.exceptions import SubscriptionException
from tests.unit.events.test_dispatcher import DummyHandler

def test_event_bus_registrations_conflicts():
    bus = EventBus()
    handler = DummyHandler()
    filt = SubscriptionFilter()
    
    bus.subscribe("sub-1", handler, filt)
    
    # 1. Duplicate ID raises SubscriptionException
    with pytest.raises(SubscriptionException):
        bus.subscribe("sub-1", DummyHandler(), filt)
        
    # 2. Duplicate handler & filter raises SubscriptionException
    with pytest.raises(SubscriptionException):
        bus.subscribe("sub-other", handler, filt)

def test_event_bus_replay():
    bus = EventBus()
    handler = DummyHandler()
    
    # Publish 2 events
    e1 = EventEnvelope(
        event_id="evt-rep-1", event=SystemGenericEvent(message="first"), source=EventSource.SYSTEM,
        trace_id="t1", span_id="s1", timestamp=time.time() - 5, correlation_id="c1"
    )
    e2 = EventEnvelope(
        event_id="evt-rep-2", event=SystemGenericEvent(message="second"), source=EventSource.SYSTEM,
        trace_id="t1", span_id="s2", timestamp=time.time(), correlation_id="c1"
    )
    
    bus.publish(e1)
    bus.publish(e2)
    
    # Replay history to handler
    assert len(handler.handled_records) == 0
    bus.replay_store.replay(handler)
    assert len(handler.handled_records) == 2
    assert handler.handled_records[0].event_id == "evt-rep-1"

def test_event_bus_delivery_policies():
    bus = EventBus()
    envelope = EventEnvelope(
        event_id="evt-at-least-once", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        delivery_policy=DeliveryPolicy.AT_LEAST_ONCE,
        trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    
    with pytest.raises(NotImplementedError):
        bus.publish(envelope)

def test_event_bus_async_stubs():
    bus = EventBus()
    envelope = EventEnvelope(
        event_id="evt-async", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    
    with pytest.raises(NotImplementedError):
        bus.publish_async(envelope)
