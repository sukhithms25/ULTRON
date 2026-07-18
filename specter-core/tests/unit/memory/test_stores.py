import time
from app.memory.working_memory import WorkingMemory
from app.memory.episodic_memory import EpisodicMemory
from app.memory.semantic_memory import SemanticMemory
from app.memory.execution_memory import ExecutionMemory
from app.memory.schemas import MemoryRecord, MemoryProvenance, MemoryType, MemoryPolicy

def test_working_memory_snapshots():
    working = WorkingMemory()
    r1 = MemoryRecord(
        id="w-1",
        timestamp=time.time(),
        source=MemoryProvenance.user,
        payload={"msg": "first"}
    )
    working.put(r1)
    
    # 1. Take Snapshot
    snap = working.create_snapshot("snap-1")
    assert len(snap.records) == 1
    assert snap.records[0].id == "w-1"
    
    # Insert another
    r2 = MemoryRecord(
        id="w-2",
        timestamp=time.time(),
        source=MemoryProvenance.cognitive,
        payload={"msg": "second"}
    )
    working.put(r2)
    assert working.get("w-2") is not None
    
    # 2. Restore Snapshot
    working.restore_snapshot(snap)
    assert working.get("w-1") is not None
    assert working.get("w-2") is None

def test_stores_put_get():
    epi = EpisodicMemory()
    sem = SemanticMemory()
    exe = ExecutionMemory()
    
    r_epi = MemoryRecord(id="e-1", timestamp=time.time(), source=MemoryProvenance.perception, memory_type=MemoryType.EPISODIC)
    r_sem = MemoryRecord(id="s-1", timestamp=time.time(), source=MemoryProvenance.cognitive, memory_type=MemoryType.SEMANTIC)
    r_exe = MemoryRecord(id="x-1", timestamp=time.time(), source=MemoryProvenance.executive, memory_type=MemoryType.EXECUTION)
    
    epi.put(r_epi)
    sem.put(r_sem)
    exe.put(r_exe)
    
    assert epi.get("e-1") == r_epi
    assert sem.get("s-1") == r_sem
    assert exe.get("x-1") == r_exe

def test_stores_compaction():
    working = WorkingMemory()
    policy = MemoryPolicy(retention_days=30, importance_threshold=0.7)
    
    # Below importance threshold
    r_low = MemoryRecord(id="low-1", timestamp=time.time(), source=MemoryProvenance.user, importance=0.4)
    # Above importance threshold
    r_high = MemoryRecord(id="high-1", timestamp=time.time(), source=MemoryProvenance.user, importance=0.9)
    
    working.put(r_low)
    working.put(r_high)
    
    working.compact(policy)
    assert working.get("low-1") is None
    assert working.get("high-1") is not None
