class ExecutiveException(Exception):
    """Base exception for all Executive Layer operations."""
    pass

class PermissionDeniedException(ExecutiveException):
    """Raised when an action request violates security policies."""
    pass

class ApprovalRejectedException(ExecutiveException):
    """Raised when a user or administrator rejects confirmation for an action."""
    pass

class ExecutionFailedException(ExecutiveException):
    """Raised when process execution fails at runtime."""
    pass

class RollbackFailedException(ExecutiveException):
    """Raised when compensating rollback actions fail to run successfully."""
    pass
