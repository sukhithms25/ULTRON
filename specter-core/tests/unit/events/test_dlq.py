import time
from app.events.dead_letter_queue import DeadLetterQueue
from app.events.schemas import EventEnvelope, EventSource, EventState
from app.events.event import SystemGenericEvent

def test_dead_letter_queue():
    dlq = DeadLetterQueue()
    envelope = EventEnvelope(
        event_id="e-dlq", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    
    assert dlq.size() == 0
    
    dlq.push(envelope, "Validation Failure simulated")
    assert dlq.size() == 1
    assert envelope.state == EventState.DEAD_LETTERED
    assert envelope.metadata["dlq_reason"] == "Validation Failure simulated"
    
    popped = dlq.pop_all()
    assert len(popped) == 1
    assert dlq.size() == 0
