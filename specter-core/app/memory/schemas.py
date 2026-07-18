from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Tuple

class MemoryType(str, Enum):
    """Types of cognitive storage partitions."""
    WORKING = "WORKING"
    EPISODIC = "EPISODIC"
    SEMANTIC = "SEMANTIC"
    EXECUTION = "EXECUTION"

class MemoryRelationshipType(str, Enum):
    """Semantic edges binding multiple memory nodes."""
    PARENT = "PARENT"
    CHILD = "CHILD"
    CAUSES = "CAUSES"
    RESULT_OF = "RESULT_OF"
    DERIVED_FROM = "DERIVED_FROM"
    REFERENCES = "REFERENCES"

class MemoryProvenance(str, Enum):
    """The origin of a memory record."""
    perception = "perception"
    cognitive = "cognitive"
    executive = "executive"
    tool = "tool"
    user = "user"
    runtime = "runtime"

class MemoryPolicy(BaseModel):
    """Retention, expiration, and consolidation configurations."""
    retention_days: int = 30
    expiration: bool = False
    consolidate: bool = True
    archive: bool = False
    importance_threshold: float = 0.5

class MemoryRecord(BaseModel):
    """A single structured chunk of knowledge in the graph."""
    id: str
    timestamp: float
    source: MemoryProvenance
    confidence: float = 1.0
    importance: float = 0.5
    tags: List[str] = Field(default_factory=list)
    relationships: List[Tuple[MemoryRelationshipType, str]] = Field(default_factory=list)
    payload: Dict[str, Any] = Field(default_factory=dict)
    expiration_policy: Optional[MemoryPolicy] = None
    memory_type: MemoryType = MemoryType.WORKING

class MemorySnapshot(BaseModel):
    """Volatile copy of working memory records."""
    snapshot_id: str
    timestamp: float
    records: List[MemoryRecord] = Field(default_factory=list)

class MemoryQuery(BaseModel):
    """Search arguments routing retrievals."""
    tags: List[str] = Field(default_factory=list)
    min_importance: float = 0.0
    min_confidence: float = 0.0
    keywords: List[str] = Field(default_factory=list)
    limit: int = 10
    memory_types: List[MemoryType] = Field(default_factory=list)

class MemoryEvent(BaseModel):
    """System-wide notification regarding memory mutation runs."""
    event_type: str  # "memory_created", "memory_updated", "memory_consolidated", "memory_expired", "memory_deleted"
    timestamp: float
    memory_id: str
    payload: Dict[str, Any] = Field(default_factory=dict)
