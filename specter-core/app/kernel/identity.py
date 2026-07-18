import uuid
import secrets

class IdentityProvider:
    """Provides unique tracing identifiers and process IDs across the platform."""

    @staticmethod
    def generate_uuid() -> str:
        """Returns standard cryptographically secure uuid4 string."""
        return str(uuid.uuid4())

    @staticmethod
    def generate_trace_id() -> str:
        """Generates 128-bit trace correlation identifiers."""
        return secrets.token_hex(16)

    @staticmethod
    def generate_span_id() -> str:
        """Generates 64-bit span trace identifier."""
        return secrets.token_hex(8)
