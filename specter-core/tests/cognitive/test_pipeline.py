import pytest
from unittest.mock import MagicMock
from app.cognitive.reasoning_engine import ReasoningEngine
from app.cognitive.intent_engine import IntentEngine
from app.cognitive.goal_manager import GoalManager
from app.cognitive.planner import CognitivePlanner
from app.cognitive.context_builder import ContextBuilder
from app.cognitive.prompt_composer import PromptComposer
from app.cognitive.model_router import ModelRouter
from app.cognitive.reflection_engine import ReflectionEngine
from app.cognitive.providers.base import BaseProvider
from app.cognitive.schemas import ReasoningResponse, TokenUsage, ModelMetadata

class DummyProvider(BaseProvider):
    def initialize(self) -> None: pass
    def shutdown(self) -> None: pass
    def health(self): return MagicMock()
    def generate(self, request):
        return ReasoningResponse(
            content="Plan step: list files",
            finish_reason="stop",
            token_usage=TokenUsage(input_tokens=10, output_tokens=5, total_tokens=15)
        )
    def stream(self, request):
        yield self.generate(request)
    def embed(self, texts):
        return [[0.1, 0.2]]
    def metadata(self):
        return ModelMetadata(name="dummy", provider="mock", context_window=4096)
    def supports(self, capability):
        return True

def test_reasoning_pipeline_execution():
    intent_eng = IntentEngine()
    goal_mgr = GoalManager()
    planner = CognitivePlanner()
    ctx_builder = ContextBuilder()
    composer = PromptComposer()
    router = ModelRouter()
    reflection_eng = ReflectionEngine()
    
    engine = ReasoningEngine(
        intent_engine=intent_eng,
        goal_manager=goal_mgr,
        planner=planner,
        context_builder=ctx_builder,
        prompt_composer=composer,
        model_router=router,
        reflection_engine=reflection_eng
    )
    
    provider = DummyProvider()
    
    raw_context = {
        "goal": {"description": "Deploy app"},
        "task": {"description": "Build bundle"}
    }
    
    result = engine.execute_pipeline(
        prompt_str="run Deploy the application",
        provider=provider,
        raw_context_data=raw_context,
        system_prompt_template="System guidelines.",
        constraints=["constraint 1"]
    )
    
    # Assert each pipeline step's result
    assert result["intent"]["intent"] == "command"
    assert result["goal"]["id"] == "g-101"
    assert result["plan"].strategy == "simple"
    assert result["routed_model"] == "reasoning-model-llama3-70b"
    assert result["response"].content == "Plan step: list files"
    assert result["reflection"]["valid"] is True
