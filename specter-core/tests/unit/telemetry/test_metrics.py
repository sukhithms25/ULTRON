import time
import pytest
from app.telemetry.metrics import MetricsCollector
from app.telemetry.exceptions import MetricException


def test_counter_starts_at_zero():
    mc = MetricsCollector()
    c = mc.counter("my_counter")
    assert c.value == 0.0


def test_counter_increments():
    mc = MetricsCollector()
    mc.increment("hits", amount=3)
    mc.increment("hits", amount=2)
    assert mc.counter("hits").value == 5.0


def test_counter_cannot_decrement():
    mc = MetricsCollector()
    with pytest.raises(MetricException):
        mc.counter("c").increment(-1)


def test_gauge_set_and_get():
    mc = MetricsCollector()
    mc.set_gauge("active_connections", 42.0)
    assert mc.gauge("active_connections").value == 42.0


def test_gauge_increment_decrement():
    mc = MetricsCollector()
    g = mc.gauge("queue_depth")
    g.set(10)
    g.increment(5)
    g.decrement(3)
    assert g.value == 12.0


def test_histogram_records_samples():
    mc = MetricsCollector()
    mc.record_histogram("response_size", 100)
    mc.record_histogram("response_size", 200)
    mc.record_histogram("response_size", 300)
    h = mc.histogram("response_size")
    assert h.count == 3
    assert h.mean == 200.0
    assert h.minimum == 100.0
    assert h.maximum == 300.0


def test_timer_records_manual_duration():
    mc = MetricsCollector()
    mc.record_timing("request_duration_ms", 150.0)
    t = mc.timer("request_duration_ms")
    assert t.count == 1
    assert t.mean_ms == 150.0


def test_timer_start_stop():
    mc = MetricsCollector()
    t = mc.timer("op_timer")
    t.start()
    time.sleep(0.01)
    elapsed = t.stop()
    assert elapsed >= 8.0  # at least ~8ms (10ms sleep - tolerance)
    assert t.count == 1


def test_timer_stop_without_start_raises():
    mc = MetricsCollector()
    t = mc.timer("bad_timer")
    with pytest.raises(MetricException):
        t.stop()


def test_metrics_are_tagged():
    mc = MetricsCollector()
    mc.increment("events_total", tags={"type": "click"})
    mc.increment("events_total", tags={"type": "hover"})
    click_counter = mc.counter("events_total", {"type": "click"})
    hover_counter = mc.counter("events_total", {"type": "hover"})
    assert click_counter.value == 1.0
    assert hover_counter.value == 1.0


def test_summary_returns_dict():
    mc = MetricsCollector()
    mc.increment("x")
    summary = mc.summary()
    assert "counters" in summary
    assert "gauges" in summary
    assert "histograms" in summary
    assert "timers" in summary


def test_all_records_appended():
    mc = MetricsCollector()
    mc.increment("a")
    mc.set_gauge("b", 5.0)
    records = mc.all_records()
    assert len(records) == 2
