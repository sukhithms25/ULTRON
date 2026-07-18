import time
from typing import Any, Dict, List, Optional
from app.telemetry.schemas import MetricRecord, MetricType
from app.telemetry.exceptions import MetricException


class _CounterMetric:
    def __init__(self, name: str, tags: Dict[str, str]):
        self.name = name
        self.tags = tags
        self._value: float = 0.0

    def increment(self, amount: float = 1.0) -> None:
        if amount < 0:
            raise MetricException(f"Counter '{self.name}' cannot be decremented.")
        self._value += amount

    @property
    def value(self) -> float:
        return self._value


class _GaugeMetric:
    def __init__(self, name: str, tags: Dict[str, str]):
        self.name = name
        self.tags = tags
        self._value: float = 0.0

    def set(self, value: float) -> None:
        self._value = value

    def increment(self, amount: float = 1.0) -> None:
        self._value += amount

    def decrement(self, amount: float = 1.0) -> None:
        self._value -= amount

    @property
    def value(self) -> float:
        return self._value


class _HistogramMetric:
    def __init__(self, name: str, tags: Dict[str, str]):
        self.name = name
        self.tags = tags
        self._samples: List[float] = []

    def record(self, value: float) -> None:
        self._samples.append(value)

    @property
    def count(self) -> int:
        return len(self._samples)

    @property
    def mean(self) -> float:
        return sum(self._samples) / len(self._samples) if self._samples else 0.0

    @property
    def minimum(self) -> float:
        return min(self._samples) if self._samples else 0.0

    @property
    def maximum(self) -> float:
        return max(self._samples) if self._samples else 0.0

    @property
    def samples(self) -> List[float]:
        return list(self._samples)


class _TimerMetric:
    def __init__(self, name: str, tags: Dict[str, str]):
        self.name = name
        self.tags = tags
        self._durations: List[float] = []
        self._start: Optional[float] = None

    def start(self) -> None:
        self._start = time.time()

    def stop(self) -> float:
        if self._start is None:
            raise MetricException(f"Timer '{self.name}' was not started before stop().")
        elapsed = (time.time() - self._start) * 1000.0  # ms
        self._durations.append(elapsed)
        self._start = None
        return elapsed

    def record(self, duration_ms: float) -> None:
        self._durations.append(duration_ms)

    @property
    def count(self) -> int:
        return len(self._durations)

    @property
    def mean_ms(self) -> float:
        return sum(self._durations) / len(self._durations) if self._durations else 0.0

    @property
    def durations(self) -> List[float]:
        return list(self._durations)


class MetricsCollector:
    """
    Central metrics registry for the Specter platform.

    Supports: Counter, Gauge, Histogram, Timer.
    All metrics are keyed by (name, tags). Metrics persist across calls — caller
    retrieves the same object on repeated requests with identical name+tags.
    """

    def __init__(self) -> None:
        self._counters: Dict[str, _CounterMetric] = {}
        self._gauges: Dict[str, _GaugeMetric] = {}
        self._histograms: Dict[str, _HistogramMetric] = {}
        self._timers: Dict[str, _TimerMetric] = {}
        self._records: List[MetricRecord] = []

    def _key(self, name: str, tags: Dict[str, str]) -> str:
        return f"{name}|{','.join(f'{k}={v}' for k, v in sorted(tags.items()))}"

    # ── Counter ────────────────────────────────────────────────────────────────

    def counter(self, name: str, tags: Optional[Dict[str, str]] = None) -> _CounterMetric:
        k = self._key(name, tags or {})
        if k not in self._counters:
            self._counters[k] = _CounterMetric(name, tags or {})
        return self._counters[k]

    def increment(self, name: str, amount: float = 1.0, tags: Optional[Dict[str, str]] = None) -> None:
        c = self.counter(name, tags)
        c.increment(amount)
        self._snapshot(name, MetricType.COUNTER, c.value, tags or {})

    # ── Gauge ──────────────────────────────────────────────────────────────────

    def gauge(self, name: str, tags: Optional[Dict[str, str]] = None) -> _GaugeMetric:
        k = self._key(name, tags or {})
        if k not in self._gauges:
            self._gauges[k] = _GaugeMetric(name, tags or {})
        return self._gauges[k]

    def set_gauge(self, name: str, value: float, tags: Optional[Dict[str, str]] = None) -> None:
        g = self.gauge(name, tags)
        g.set(value)
        self._snapshot(name, MetricType.GAUGE, value, tags or {})

    # ── Histogram ──────────────────────────────────────────────────────────────

    def histogram(self, name: str, tags: Optional[Dict[str, str]] = None) -> _HistogramMetric:
        k = self._key(name, tags or {})
        if k not in self._histograms:
            self._histograms[k] = _HistogramMetric(name, tags or {})
        return self._histograms[k]

    def record_histogram(self, name: str, value: float, tags: Optional[Dict[str, str]] = None) -> None:
        h = self.histogram(name, tags)
        h.record(value)
        self._snapshot(name, MetricType.HISTOGRAM, value, tags or {})

    # ── Timer ──────────────────────────────────────────────────────────────────

    def timer(self, name: str, tags: Optional[Dict[str, str]] = None) -> _TimerMetric:
        k = self._key(name, tags or {})
        if k not in self._timers:
            self._timers[k] = _TimerMetric(name, tags or {})
        return self._timers[k]

    def record_timing(self, name: str, duration_ms: float, tags: Optional[Dict[str, str]] = None) -> None:
        t = self.timer(name, tags)
        t.record(duration_ms)
        self._snapshot(name, MetricType.TIMER, duration_ms, tags or {})

    # ── Internal snapshot ──────────────────────────────────────────────────────

    def _snapshot(self, name: str, mtype: MetricType, value: float, tags: Dict[str, str]) -> None:
        self._records.append(
            MetricRecord(name=name, metric_type=mtype, value=value, timestamp=time.time(), tags=tags)
        )

    def all_records(self) -> List[MetricRecord]:
        return list(self._records)

    def summary(self) -> Dict[str, Any]:
        return {
            "counters": {k: v.value for k, v in self._counters.items()},
            "gauges": {k: v.value for k, v in self._gauges.items()},
            "histograms": {k: {"count": v.count, "mean": v.mean} for k, v in self._histograms.items()},
            "timers": {k: {"count": v.count, "mean_ms": v.mean_ms} for k, v in self._timers.items()},
        }
