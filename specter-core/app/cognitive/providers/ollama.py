import time
from typing import List, Generator
from app.cognitive.providers.base import BaseProvider
from app.cognitive.schemas import ReasoningRequest, ReasoningResponse, ProviderHealth, ModelMetadata

class OllamaProvider(BaseProvider):
    """Local Ollama provider implementation skeleton."""

    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name
        self._is_active = False

    def initialize(self) -> None:
        self._is_active = True

    def shutdown(self) -> None:
        self._is_active = False

    def health(self) -> ProviderHealth:
        if self._is_active:
            return ProviderHealth(status="healthy", last_check_time=time.time(), message="Ollama daemon ready.", latency=0.01)
        return ProviderHealth(status="unhealthy", last_check_time=time.time(), message="Ollama provider not initialized.")

    def generate(self, request: ReasoningRequest) -> ReasoningResponse:
        raise NotImplementedError("Inference is disabled during Phase 1.")

    def stream(self, request: ReasoningRequest) -> Generator[ReasoningResponse, None, None]:
        raise NotImplementedError("Inference is disabled during Phase 1.")

    def embed(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError("Embedding is disabled during Phase 1.")

    def metadata(self) -> ModelMetadata:
        return ModelMetadata(
            name=self.model_name,
            provider="ollama",
            context_window=8192,
            capabilities=["system_instructions"]
        )

    def supports(self, capability: str) -> bool:
        return capability in self.metadata().capabilities
