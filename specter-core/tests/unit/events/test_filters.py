import time
from app.events.filters import SubscriptionFilter
from app.events.schemas import EventEnvelope, EventSource, EventPriority
from app.events.event import SystemGenericEvent

def test_subscription_filter_matches():
    event = SystemGenericEvent(message="test")
    envelope = EventEnvelope(
        event_id="evt-1",
        event=event,
        source=EventSource.PERCEPTION,
        priority=EventPriority.HIGH,
        trace_id="t1",
        span_id="s1",
        timestamp=time.time(),
        correlation_id="c1",
        metadata={"tags": ["sensor", "window"]}
    )
    
    # 1. Matching cases
    filter_ok = SubscriptionFilter(
        event_types=["system.generic"],
        sources=[EventSource.PERCEPTION],
        priorities=[EventPriority.HIGH],
        tags=["sensor"]
    )
    assert filter_ok.matches(envelope) is True
    
    # 2. Non-matching type
    filter_mismatch_type = SubscriptionFilter(event_types=["memory.created"])
    assert filter_mismatch_type.matches(envelope) is False
    
    # 3. Non-matching source
    filter_mismatch_src = SubscriptionFilter(sources=[EventSource.MEMORY])
    assert filter_mismatch_src.matches(envelope) is False
    
    # 4. Custom lambda predicate matching
    filter_lambda = SubscriptionFilter(predicate=lambda ev: ev.correlation_id == "c1")
    assert filter_lambda.matches(envelope) is True
