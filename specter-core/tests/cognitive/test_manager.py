import pytest
from app.cognitive.manager import CognitiveManager
from app.cognitive.providers.ollama import OllamaProvider
from app.cognitive.providers.openai import OpenAIProvider
from app.cognitive.planner import CognitivePlanner

def test_manager_registration():
    mgr = CognitiveManager()
    
    # Register providers
    ollama = OllamaProvider()
    openai = OpenAIProvider()
    mgr.register_provider("ollama", ollama)
    mgr.register_provider("openai", openai)
    
    assert mgr.get_active_provider() == ollama  # Automatically becomes active first
    
    mgr.set_active_provider("openai")
    assert mgr.get_active_provider() == openai
    
    with pytest.raises(KeyError):
        mgr.set_active_provider("invalid-provider")

def test_manager_session_management():
    mgr = CognitiveManager()
    session = mgr.create_session("sess-123", token_budget=2000)
    assert session.session_id == "sess-123"
    assert session.session_model.token_budget == 2000
    
    retrieved = mgr.get_session("sess-123")
    assert retrieved == session

def test_manager_planner_registration():
    mgr = CognitiveManager()
    planner = CognitivePlanner()
    mgr.register_planner("default", planner)
    assert mgr.planners["default"] == planner
