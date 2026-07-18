class EventException(Exception):
    """Base exception for all event subsystem actions."""
    pass

class SubscriptionException(EventException):
    """Raised when registering invalid or conflicting event handlers."""
    pass

class DispatchException(EventException):
    """Raised when priority queuing or handler dispatch loops crash."""
    pass

class DeadLetterException(EventException):
    """Raised when dead-letter queue insertions fail or are rejected."""
    pass
