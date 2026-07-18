from enum import Enum

class ServiceLifetime(str, Enum):
    """Lifetime cycles coordinating constructed instances inside DI containers."""
    SINGLETON = "SINGLETON"
    SCOPED = "SCOPED"
    TRANSIENT = "TRANSIENT"
