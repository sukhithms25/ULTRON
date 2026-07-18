import pytest
from app.cognitive.providers import (
    OllamaProvider, OpenAIProvider, ClaudeProvider, GeminiProvider
)
from app.cognitive.schemas import ReasoningRequest

@pytest.fixture
def reasoning_request():
    return ReasoningRequest(system_prompt="system", messages=[])

def test_ollama_provider_contract(reasoning_request):
    prov = OllamaProvider(model_name="llama3")
    prov.initialize()
    assert prov.metadata().provider == "ollama"
    assert prov.supports("system_instructions") is True
    assert prov.supports("vision") is False
    assert prov.health().status == "healthy"
    
    with pytest.raises(NotImplementedError):
        prov.generate(reasoning_request)
    with pytest.raises(NotImplementedError):
        list(prov.stream(reasoning_request))
    with pytest.raises(NotImplementedError):
        prov.embed(["text"])
        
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
