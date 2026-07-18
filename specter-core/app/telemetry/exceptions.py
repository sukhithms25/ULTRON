class TelemetryException(Exception):
    """Base exception for the telemetry subsystem."""


class TraceException(TelemetryException):
    """Raised on tracing contract violations (e.g., finishing an unknown span)."""


class MetricException(TelemetryException):
    """Raised when a metric operation is invalid (e.g., decrementing a counter)."""


class AuditException(TelemetryException):
    """Raised when an audit record fails validation or persistence."""


class HealthException(TelemetryException):
    """Raised when a health check itself crashes or returns an invalid state."""
