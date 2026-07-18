from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


# ── Log Levels ─────────────────────────────────────────────────────────────────

class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# ── Metric Types ───────────────────────────────────────────────────────────────

class MetricType(str, Enum):
    COUNTER = "COUNTER"
    GAUGE = "GAUGE"
    HISTOGRAM = "HISTOGRAM"
    TIMER = "TIMER"


# ── Health States ──────────────────────────────────────────────────────────────

class HealthStatus(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNHEALTHY = "UNHEALTHY"
    UNKNOWN = "UNKNOWN"


# ── Schemas ────────────────────────────────────────────────────────────────────

@dataclass
class LogRecord:
    timestamp: float
    level: LogLevel
    subsystem: str
    message: str
    trace_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricRecord:
    name: str
    metric_type: MetricType
    value: float
    timestamp: float
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class SpanRecord:
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    operation: str
    start_time: float
    end_time: Optional[float] = None
    duration: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class TraceRecord:
    trace_id: str
    root_operation: str
    start_time: float
    end_time: Optional[float] = None
    spans: list = field(default_factory=list)


@dataclass
class AuditRecord:
    timestamp: float
    actor: str
    action: str
    resource: str
    result: str
    reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HealthReport:
    subsystem: str
    status: HealthStatus
    timestamp: float
    message: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProfileResult:
    operation: str
    start_time: float
    end_time: float
    elapsed_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
