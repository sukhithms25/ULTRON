import time
import pytest
from app.events.middleware import ValidationMiddleware, LoggingMiddleware, MetricsMiddleware
from app.events.schemas import EventEnvelope, EventSource
from app.events.event import SystemGenericEvent
from app.events.exceptions import EventException

def test_validation_middleware():
    mw = ValidationMiddleware()
    event = SystemGenericEvent()
    
    # Missing span_id, trace_id, event_id
    env_invalid = EventEnvelope(
        event_id="", event=event, source=EventSource.SYSTEM,
        trace_id="", span_id="", timestamp=time.time(), correlation_id="c1"
    )
    
    with pytest.raises(EventException):
        mw.process(env_invalid)

def test_logging_and_metrics_middlewares():
    log_mw = LoggingMiddleware()
    met_mw = MetricsMiddleware()
    
    envelope = EventEnvelope(
        event_id="evt-x", event=SystemGenericEvent(), source=EventSource.SYSTEM,
        trace_id="t1", span_id="s1", timestamp=time.time(), correlation_id="c1"
    )
    
    log_mw.process(envelope)
    met_mw.process(envelope)
    
    assert len(log_mw.logs) == 1
    assert "PUBLISH" in log_mw.logs[0]
    assert met_mw.counts["system.generic"] == 1
