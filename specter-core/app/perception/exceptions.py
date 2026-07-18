class PerceptionException(Exception):
    """Base exception for all Perception Layer operations."""
    pass

class SensorInitializationException(PerceptionException):
    """Raised when a sensor fails to register or initialize."""
    pass

class AggregationException(PerceptionException):
    """Raised when merging or aggregating telemetry fails."""
    pass
