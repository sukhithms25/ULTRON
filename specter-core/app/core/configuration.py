from pydantic import BaseModel, Field
from typing import Dict, Any

class RuntimeConfig(BaseModel):
    """Orchestration settings."""
    heartbeat_interval: float = 5.0
    recovery_attempts: int = 3

class MemoryConfig(BaseModel):
    """Storage thresholds."""
    consolidation_threshold: float = 0.6
    retention_days: int = 30

class PerceptionConfig(BaseModel):
    """Observer constraints."""
    poll_interval_seconds: float = 1.0

class ExecutiveConfig(BaseModel):
    """Validation gates settings."""
    requires_approval: bool = True
    workspace_root: str = "E:\\BUILD\\ULTRON"

class SpecterConfig(BaseModel):
    """Global configuration envelope."""
    environment: str = "development"
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    perception: PerceptionConfig = Field(default_factory=PerceptionConfig)
    executive: ExecutiveConfig = Field(default_factory=ExecutiveConfig)
    settings: Dict[str, Any] = Field(default_factory=dict)
