class ToolException(Exception):
    """Base exception for all tool operations."""
    pass

class ToolNotFoundException(ToolException):
    """Raised when a requested capability or tool name cannot be resolved."""
    pass

class ToolValidationError(ToolException):
    """Raised when tool parameter validation checks fail."""
    pass

class ToolExecutionException(ToolException):
    """Raised when a tool execution crashes or encounters runtime failures."""
    pass
