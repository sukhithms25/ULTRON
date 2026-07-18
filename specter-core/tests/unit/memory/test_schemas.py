import time
from app.memory.schemas import (
    MemoryType, MemoryRelationshipType, MemoryProvenance, 
    MemoryPolicy, MemoryRecord, MemoryQuery
)

def test_memory_record_schema():
    policy = MemoryPolicy(retention_days=10, consolidation=True, importance_threshold=0.6)
    rec = MemoryRecord(
        id="mem-1",
        timestamp=time.time(),
        source=MemoryProvenance.cognitive,
        confidence=0.9,
        importance=0.8,
        tags=["rules", "plan"],
        relationships=[(MemoryRelationshipType.PARENT, "mem-0")],
        payload={"task": "boot"},
        expiration_policy=policy,
        memory_type=MemoryType.WORKING
    )
    assert rec.id == "mem-1"
    assert rec.source == MemoryProvenance.cognitive
    assert rec.relationships[0][0] == MemoryRelationshipType.PARENT
    assert rec.expiration_policy.retention_days == 10
