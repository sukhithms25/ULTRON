import pytest
from app.cognitive.model_router import ModelRouter
from app.cognitive.exceptions import ModelRouteException
from app.cognitive.schemas import ReasoningRequest

def test_model_router_decisions():
    router = ModelRouter()
    
    assert router.route("coding") == "code-model-llama3-coder"
    assert router.route("general_reasoning") == "reasoning-model-llama3-70b"
    assert router.route("vision") == "vision-model-llava"

    with pytest.raises(ModelRouteException):
        router.route("unknown_category")

def test_determine_category():
    router = ModelRouter()
    
    req1 = ReasoningRequest(system_prompt="", messages=[], router_choices={"category": "coding"})
    assert router.determine_category(req1) == "coding"
    
    req2 = ReasoningRequest(system_prompt="", messages=[])
    assert router.determine_category(req2) == "general_reasoning"
