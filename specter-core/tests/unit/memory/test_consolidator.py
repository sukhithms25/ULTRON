import time
from app.memory.consolidator import Consolidator
from app.memory.memory_bus import MemoryBus
from app.memory.working_memory import WorkingMemory
from app.memory.episodic_memory import EpisodicMemory
from app.memory.semantic_memory import SemanticMemory
from app.memory.schemas import MemoryRecord, MemoryProvenance, MemoryType, MemoryPolicy, MemoryEvent

def test_consolidation_rules():
    bus = MemoryBus()
    working = WorkingMemory()
    episodic = EpisodicMemory()
    semantic = SemanticMemory()
    
    stores = {
        MemoryType.WORKING: working,
        MemoryType.EPISODIC: episodic,
        MemoryType.SEMANTIC: semantic
    }
    
    events = []
    bus.subscribe(lambda ev: events.append(ev))
    
    consolidator = Consolidator(stores, bus)
    
    # 1. Fact tag record (above threshold) -> SEMANTIC
    r_fact = MemoryRecord(
        id="f-1",
        timestamp=time.time(),
        source=MemoryProvenance.cognitive,
        importance=0.8,
        tags=["fact", "logic"]
    )
    # 2. Episode tag record (above threshold) -> EPISODIC
    r_ep = MemoryRecord(
        id="ep-1",
        timestamp=time.time(),
        source=MemoryProvenance.user,
        importance=0.9,
        tags=["episode"]
    )
    # 3. Below threshold record -> Stays in WORKING
    r_low = MemoryRecord(
        id="low-1",
        timestamp=time.time(),
        source=MemoryProvenance.perception,
        importance=0.3
    )
    
    working.put(r_fact)
    working.put(r_ep)
    working.put(r_low)
    
    policy = MemoryPolicy(importance_threshold=0.6)
    count = consolidator.consolidate_working_memory(policy)
    
    assert count == 2
    
    # Check destinations
    assert semantic.get("f-1") is not None
    assert episodic.get("ep-1") is not None
    assert working.get("low-1") is not None
    
    # Check consolidation events published
    assert len(events) == 2
    assert any(ev.event_type == "memory_consolidated" and ev.memory_id == "f-1" for ev in events)
