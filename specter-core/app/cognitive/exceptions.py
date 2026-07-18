class CognitiveException(Exception):
    """Base exception for the cognitive module."""
    pass

class ProviderException(CognitiveException):
    """Base exception for AI provider operations."""
    pass

class ProviderConnectionException(ProviderException):
    """Raised when connection to provider host fails."""
    pass

class ProviderTimeoutException(ProviderException):
    """Raised when provider call times out."""
    pass

class ProviderRateLimitException(ProviderException):
    """Raised when provider rate limits are exceeded."""
    pass

class ProviderAuthException(ProviderException):
    """Raised when authentication credentials fail."""
    pass

class ModelRouteException(CognitiveException):
    """Raised when model routing fails or model configuration is missing."""
    pass

class TokenBudgetExceededException(CognitiveException):
    """Raised when token budget validation fails and truncation cannot reduce size further."""
    pass
