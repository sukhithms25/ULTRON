class MemoryException(Exception):
    """Base exception for all memory operations."""
    pass

class MemoryNotFoundException(MemoryException):
    """Raised when a specific memory record ID is not found."""
    pass

class MemoryAccessError(MemoryException):
    """Raised when memory validation, permissions or locks block access."""
    pass

class ConsolidationException(MemoryException):
    """Raised when working-to-episodic consolidation triggers fail."""
    pass
