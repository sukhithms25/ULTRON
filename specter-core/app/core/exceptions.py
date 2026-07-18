class DIException(Exception):
    """Base exception for all dependency injection operations."""
    pass

class CircularDependencyException(DIException):
    """Raised when circular reference cycles are detected in registration bounds."""
    pass

class DependencyValidationException(DIException):
    """Raised when dependency constraints (missing, duplicates, lifetime mismatch) fail."""
    pass

class BootException(DIException):
    """Raised when Composition Root phases abort."""
    pass
