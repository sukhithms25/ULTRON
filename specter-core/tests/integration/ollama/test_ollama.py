import pytest
from app.cognitive.providers.ollama import OllamaProvider
from app.cognitive.schemas import ReasoningRequest, Message
from app.cognitive.exceptions import ProviderException

@pytest.fixture
def provider():
    # Setup Ollama provider with a known available model
    prov = OllamaProvider(model_name="llama3:latest")
    prov.initialize()
    yield prov
    prov.shutdown()

def test_ollama_health(provider):
    health = provider.health()
    assert health.status == "healthy"
    assert health.latency is not None

def test_ollama_discover_models(provider):
    models = provider.discover_models()
    assert len(models) > 0
    assert any("llama3" in m or "qwen" in m or "deepseek" in m for m in models)

def test_ollama_model_metadata(provider):
    meta = provider.metadata()
    assert meta.provider == "ollama"
    assert meta.context_window > 0
    assert meta.family is not None

def test_ollama_generate(provider):
    # Perform a fast check using llama3
    request = ReasoningRequest(
        system_prompt="You are a unit testing mock. Reply only with the word 'ACK'.",
        messages=[Message(role="user", content="Test prompt")]
    )
    response = provider.generate(request)
    assert response.content is not None
    assert "ACK" in response.content.upper()
    assert response.token_usage is not None
    assert response.token_usage.input_tokens > 0
    assert response.token_usage.output_tokens > 0

def test_ollama_stream(provider):
    request = ReasoningRequest(
        system_prompt="You are a unit testing mock. Reply only with the word 'ACK'.",
        messages=[Message(role="user", content="Test prompt")]
    )
    chunks = list(provider.stream(request))
    assert len(chunks) > 0
    
    # Combined content should have ACK
    full_content = "".join(c.content for c in chunks)
    assert "ACK" in full_content.upper()
    
    # The final chunk should contain TokenUsage metadata
    final_chunk = chunks[-1]
    assert final_chunk.finish_reason == "stop"
    assert final_chunk.token_usage is not None
    assert final_chunk.token_usage.input_tokens > 0
    assert final_chunk.token_usage.output_tokens > 0

def test_ollama_embed(provider):
    try:
        vectors = provider.embed(["Hello world", "Specter system"])
        assert len(vectors) == 2
        assert len(vectors[0]) > 0
        assert isinstance(vectors[0][0], float)
    except ProviderException as e:
        if "support embeddings" in str(e).lower():
            pytest.skip(f"Local Ollama server does not support embeddings: {e}")
        raise
