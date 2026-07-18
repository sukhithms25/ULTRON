import time
import pytest
from app.events.dispatcher import EventDispatcher
from app.events.dead_letter_queue import DeadLetterQueue
from app.events.event_handler import EventHandler
from app.events.subscriptions import Subscription
from app.events.filters import SubscriptionFilter
from app.events.schemas import EventEnvelope, EventSource, EventPriority, EventState, RetryPolicy
from app.events.event import SystemGenericEvent

class DummyHandler(EventHandler):
    def __init__(self, key=""):
        self.key = key
        self.handled_records = []
        self.should_crash = False
        self.crashes_count = 0
        
    def handles(self, event_type: str) -> bool:
        return True
        
    def handle(self, envelope: EventEnvelope) -> None:
        if self.should_crash:
            self.crashes_count += 1
            raise RuntimeError("Handler crash simulated")
        self.handled_records.append(envelope)

def test_dispatcher_priority_sorting():
    dlq = DeadLetterQueue()
    dispatcher = EventDispatcher(dlq)
    
    handler = DummyHandler()
    sub = Subscription("sub-1", handler, SubscriptionFilter())
    
    # Enqueue normal priority event
    env_normal = EventEnvelope(
        event_id="e-normal", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        priority=EventPriority.NORMAL, trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    # Enqueue critical priority event
    env_critical = EventEnvelope(
        event_id="e-critical", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        priority=EventPriority.CRITICAL, trace_id="t1", span_id="s2", timestamp=time.time(), correlation_id="c1"
    )
    
    dispatcher.enqueue(env_normal, [sub])
    dispatcher.enqueue(env_critical, [sub])
    
    # First dispatch should pull CRITICAL
    dispatcher.dispatch_next()
    assert len(handler.handled_records) == 1
    assert handler.handled_records[0].event_id == "e-critical"
    
    # Second dispatch pulls NORMAL
    dispatcher.dispatch_next()
    assert len(handler.handled_records) == 2
    assert handler.handled_records[1].event_id == "e-normal"

def test_dispatcher_retry_fixed_backoff():
    dlq = DeadLetterQueue()
    dispatcher = EventDispatcher(dlq)
    
    handler = DummyHandler()
    handler.should_crash = True
    
    sub = Subscription("sub-fail", handler, SubscriptionFilter())
    env = EventEnvelope(
        event_id="e-fail", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        priority=EventPriority.NORMAL, retry_policy=RetryPolicy.FIXED,
        trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    
    dispatcher.enqueue(env, [sub])
    dispatcher.dispatch_next()
    
    # Max retries = 2. Total attempts = 1 initial + 2 retries = 3 crashes.
    assert handler.crashes_count == 3
    assert dlq.size() == 1
    assert env.state == EventState.FAILED
