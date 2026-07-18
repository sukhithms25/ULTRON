from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Message(BaseModel):
    """A single conversation message."""
    role: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Conversation(BaseModel):
    """Tracks conversation history, message list, and summary state."""
    messages: List[Message] = Field(default_factory=list)
    summary: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TokenUsage(BaseModel):
    """Statistics about token consumption."""
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0

class ModelMetadata(BaseModel):
    """Details about a model's limits and capabilities."""
    name: str
    provider: str
    context_window: int
    family: Optional[str] = None
    supports_chat: bool = True
    supports_embeddings: bool = True
    supports_streaming: bool = True
    parameter_size: Optional[str] = None
    capabilities: List[str] = Field(default_factory=list)

class ReasoningRequest(BaseModel):
    """The generation request wrapper sent to AI providers."""
    system_prompt: str
    messages: List[Message]
    token_bounds: Optional[int] = None
    router_choices: Dict[str, Any] = Field(default_factory=dict)

class ReasoningResponse(BaseModel):
    """Output results and usage metrics from text generation."""
    content: str
    finish_reason: str
    token_usage: Optional[TokenUsage] = None

class Prompt(BaseModel):
    """Prompt object created by compiling prompts."""
    system_prompt: str
    user_prompt: str

class Context(BaseModel):
    """Structured representation of active environment states."""
    goal: Dict[str, Any]
    task: Dict[str, Any]
    memory: Dict[str, Any]
    conversation: Dict[str, Any]
    events: Dict[str, Any]
    plugins: Dict[str, Any]
    tools: Dict[str, Any]
    environment: Dict[str, Any]

class ProviderHealth(BaseModel):
    """Model provider connectivity status."""
    status: str
    last_check_time: float
    message: Optional[str] = None
    latency: Optional[float] = None

class ReasoningSession(BaseModel):
    """Session tracker for active agent goals and contexts."""
    session_id: str
    conversation: Conversation = Field(default_factory=Conversation)
    active_goals: List[Dict[str, Any]] = Field(default_factory=list)
    token_budget: int = 4096

class ExecutionPlan(BaseModel):
    """High level task strategy and planned model routing."""
    id: str
    strategy: str
    steps: List[Dict[str, Any]] = Field(default_factory=list)
    target_model: str
