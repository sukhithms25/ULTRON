class RuntimeException(Exception):
    """Base exception for all Runtime layer operations."""
    pass

class DependencyException(RuntimeException):
    """Raised when dependency resolution fails or circular checks trip."""
    pass

class LifecycleException(RuntimeException):
    """Raised when an invalid lifecycle transition is attempted."""
    pass
