class KernelException(Exception):
    """Base exception for all Specter Kernel layer operations."""
    pass

class ResourceConflictException(KernelException):
    """Raised when system resource registration conflicts occur."""
    pass

class ResourceNotFoundException(KernelException):
    """Raised when looking up an unregistered resource."""
    pass
