from abc import ABC, abstractmethod
from typing import List, Generator
from app.cognitive.schemas import ReasoningRequest, ReasoningResponse, ProviderHealth, ModelMetadata

class BaseProvider(ABC):
    """Abstract base class that all AI inference providers must inherit."""

    @abstractmethod
    def initialize(self) -> None:
        """Initialize provider connections and warm dependencies."""
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Safely release connection sockets and clients."""
        pass

    @abstractmethod
    def health(self) -> ProviderHealth:
        """Assess latency and host connectivity of the inference endpoint."""
        pass

    @abstractmethod
    def generate(self, request: ReasoningRequest) -> ReasoningResponse:
        """Execute a single synchronous generation call."""
        pass

    @abstractmethod
    def stream(self, request: ReasoningRequest) -> Generator[ReasoningResponse, None, None]:
        """Execute text generation streaming chunk deltas dynamically."""
        pass

    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate float vector embeddings for the provided texts."""
        pass

    @abstractmethod
    def metadata(self) -> ModelMetadata:
        """Retrieve model metadata context limits and limits parameters."""
        pass

    @abstractmethod
    def supports(self, capability: str) -> bool:
        """Check if provider supports capabilities like tool_calling or vision."""
        pass
