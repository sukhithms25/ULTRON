from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional

class ObservationState(str, Enum):
    """Telemetry states during sensory processing."""
    CREATED = "CREATED"
    COLLECTED = "COLLECTED"
    VALIDATED = "VALIDATED"
    AGGREGATED = "AGGREGATED"
    CONSUMED = "CONSUMED"
    EXPIRED = "EXPIRED"

class SensorMetadata(BaseModel):
    """Advertised sensory limits and features."""
    name: str
    capabilities: List[str] = Field(default_factory=list)
    priority: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    supports_polling: bool = True
    supports_events: bool = False
    active: bool = False

class Observation(BaseModel):
    """Point-in-time telemetry payload captured by a sensor."""
    id: str
    sensor_name: str
    timestamp: float
    state: ObservationState = ObservationState.CREATED
    payload: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0  # Range: [0.0, 1.0]
    priority: str = "MEDIUM"

class WorldState(BaseModel):
    """Immutable snapshot of current world telemetry context."""
    model_config = ConfigDict(frozen=True)

    timestamp: float
    git_branch: Optional[str] = None
    git_modified_files: List[str] = Field(default_factory=list)
    open_workspace: Optional[str] = None
    active_file: Optional[str] = None
    clipboard_text: Optional[str] = None
    focused_window_title: Optional[str] = None
    notifications: List[str] = Field(default_factory=list)
    env_vars: Dict[str, str] = Field(default_factory=dict)
