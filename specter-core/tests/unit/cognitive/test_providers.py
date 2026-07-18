import pytest
from unittest.mock import MagicMock
from app.cognitive.providers import (
    OllamaProvider, OpenAIProvider, ClaudeProvider, GeminiProvider
)
from app.cognitive.schemas import ReasoningRequest

@pytest.fixture
def reasoning_request():
    return ReasoningRequest(system_prompt="system", messages=[])

def test_ollama_provider_contract(monkeypatch, reasoning_request):
    # Mock the http requests to run unit tests offline
    def mock_request(self, method, path, json_data=None, stream=False):
        if path == "/api/tags":
            return {"models": [{"name": "llama3:latest"}]}
        elif path == "/api/show":
            return {
                "details": {
                    "family": "llama", 
                    "parameter_size": "8B",
                    "context_length": 8192
                }
            }
        elif path == "/":
            return {}
        elif path == "/api/chat":
            if stream:
                # Return dummy httpx response for stream
                mock_client = MagicMock()
                mock_resp = MagicMock()
                mock_resp.iter_lines.return_return = [
                    b'{"message": {"role": "assistant", "content": "A"}, "done": false}',
                    b'{"message": {"role": "assistant", "content": "K"}, "done": true, "prompt_eval_count": 5, "eval_count": 10}'
                ]
                # Mock iter_lines as iterator
                mock_resp.iter_lines.return_value = [
                    b'{"message": {"role": "assistant", "content": "A"}, "done": false}',
                    b'{"message": {"role": "assistant", "content": "K"}, "done": true, "prompt_eval_count": 5, "eval_count": 10}'
                ]
                return mock_client, mock_resp
            return {
                "message": {"role": "assistant", "content": "ACK"},
                "prompt_eval_count": 5,
                "eval_count": 10
            }
        elif path == "/api/embeddings":
            return {"embedding": [0.1, 0.2]}
        return {}

    monkeypatch.setattr(OllamaProvider, "_request_with_retry", mock_request)

    prov = OllamaProvider(model_name="llama3")
    prov.initialize()
    assert prov.metadata().provider == "ollama"
    assert prov.supports("system_instructions") is True
    assert prov.health().status == "healthy"
    
    # Test generation translation
    resp = prov.generate(reasoning_request)
    assert resp.content == "ACK"
    assert resp.token_usage.input_tokens == 5
    assert resp.token_usage.output_tokens == 10
    
    # Test streaming translation
    chunks = list(prov.stream(reasoning_request))
    assert len(chunks) == 2
    assert chunks[0].content == "A"
    assert chunks[1].token_usage.input_tokens == 5
    
    # Test embeddings
    embeds = prov.embed(["hello"])
    assert len(embeds) == 1
    assert embeds[0] == [0.1, 0.2]
        
    prov.shutdown()
    assert prov.health().status == "unhealthy"

def test_openai_provider_contract(reasoning_request):
    prov = OpenAIProvider()
    prov.initialize()
    assert prov.metadata().provider == "openai"
    assert prov.supports("vision") is True
    assert prov.health().status == "healthy"
    
    with pytest.raises(NotImplementedError):
        prov.generate(reasoning_request)
        
    prov.shutdown()

def test_claude_provider_contract(reasoning_request):
    prov = ClaudeProvider()
    prov.initialize()
    assert prov.metadata().provider == "claude"
    assert prov.supports("tool_calling") is True
    assert prov.health().status == "healthy"
    
    with pytest.raises(NotImplementedError):
        prov.generate(reasoning_request)
        
    prov.shutdown()

def test_gemini_provider_contract(reasoning_request):
    prov = GeminiProvider()
    prov.initialize()
    assert prov.metadata().provider == "gemini"
    assert prov.supports("json_output") is True
    assert prov.health().status == "healthy"
    
    with pytest.raises(NotImplementedError):
        prov.generate(reasoning_request)
        
    prov.shutdown()
