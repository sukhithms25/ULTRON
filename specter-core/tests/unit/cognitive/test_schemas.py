import pytest
from pydantic import ValidationError
from app.cognitive.schemas import (
    Message, Conversation, TokenUsage, ModelMetadata,
    ReasoningRequest, ReasoningResponse, Prompt, Context,
    ProviderHealth, ReasoningSession, ExecutionPlan
)

def test_message_validation():
    # Test valid message creation
    msg = Message(role="user", content="hello")
    assert msg.role == "user"
    assert msg.content == "hello"
    assert msg.metadata == {}

    # Test metadata addition
    msg2 = Message(role="system", content="init", metadata={"debug": True})
    assert msg2.metadata["debug"] is True

def test_conversation_validation():
    conv = Conversation(
        messages=[Message(role="user", content="hi")],
        summary="Initial contact"
    )
    assert len(conv.messages) == 1
    assert conv.summary == "Initial contact"

def test_token_usage_validation():
    usage = TokenUsage(input_tokens=10, output_tokens=5, total_tokens=15)
    assert usage.total_tokens == 15

def test_model_metadata_validation():
    meta = ModelMetadata(name="test-model", provider="test", context_window=2048, capabilities=["vision"])
    assert "vision" in meta.capabilities

def test_provider_health_validation():
    health = ProviderHealth(status="healthy", last_check_time=12345.67, latency=0.01)
    assert health.status == "healthy"

def test_reasoning_request_validation():
    req = ReasoningRequest(
        system_prompt="you are a helper",
        messages=[Message(role="user", content="hello")]
    )
    assert req.system_prompt == "you are a helper"
    assert len(req.messages) == 1

def test_execution_plan_validation():
    plan = ExecutionPlan(
        id="p-001",
        strategy="cot",
        steps=[{"step_id": "1", "description": "think"}],
        target_model="llama3"
    )
    assert plan.strategy == "cot"
    assert len(plan.steps) == 1
