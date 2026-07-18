import time
import pytest
from app.telemetry.tracer import Tracer, Span
from app.telemetry.exceptions import TraceException


def test_start_trace_returns_id():
    tracer = Tracer()
    trace_id = tracer.start_trace("root_op")
    assert trace_id is not None
    assert len(trace_id) == 32  # trace_id is 32-char hex


def test_current_trace_after_start():
    tracer = Tracer()
    trace_id = tracer.start_trace("op")
    assert tracer.current_trace() == trace_id


def test_start_span_creates_span():
    tracer = Tracer()
    tracer.start_trace("root")
    span = tracer.start_span("child_op")
    assert span is not None
    assert span.operation == "child_op"
    assert tracer.current_span() == span


def test_span_without_trace_raises():
    tracer = Tracer()
    with pytest.raises(TraceException):
        tracer.start_span("orphan")


def test_nested_spans_have_parent_child_relationship():
    tracer = Tracer()
    tracer.start_trace("root")
    parent = tracer.start_span("parent_op")
    child = tracer.start_span("child_op")
    assert child.parent_span_id == parent.span_id


def test_finish_span_records_duration():
    tracer = Tracer()
    tracer.start_trace("root")
    span = tracer.start_span("timed_op")
    time.sleep(0.01)
    record = tracer.finish_span(span)
    assert record.duration is not None
    assert record.duration >= 8.0  # at least ~8ms


def test_finish_trace_sets_end_time():
    tracer = Tracer()
    trace_id = tracer.start_trace("root")
    record = tracer.finish_trace(trace_id)
    assert record.end_time is not None


def test_spans_attached_to_trace():
    tracer = Tracer()
    trace_id = tracer.start_trace("root")
    span = tracer.start_span("s1")
    tracer.finish_span(span)
    record = tracer.finish_trace(trace_id)
    assert len(record.spans) == 1


def test_context_manager_span():
    tracer = Tracer()
    tracer.start_trace("root")
    with tracer.span("cm_op") as s:
        assert s.operation == "cm_op"
    assert len(tracer.all_spans()) == 1


def test_context_manager_captures_error():
    tracer = Tracer()
    tracer.start_trace("root")
    with pytest.raises(ValueError):
        with tracer.span("erroring_op") as s:
            raise ValueError("test error")
    records = tracer.all_spans()
    assert records[0].error == "test error"


def test_no_active_span_without_trace():
    tracer = Tracer()
    assert tracer.current_span() is None


def test_all_spans_collected():
    tracer = Tracer()
    tracer.start_trace("root")
    s1 = tracer.start_span("a")
    tracer.finish_span(s1)
    s2 = tracer.start_span("b")
    tracer.finish_span(s2)
    assert len(tracer.all_spans()) == 2
