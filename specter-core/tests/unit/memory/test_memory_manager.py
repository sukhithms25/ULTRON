import time
from app.memory.memory_manager import MemoryManager
from app.memory.schemas import MemoryRecord, MemoryProvenance, MemoryType, MemoryQuery
from app.runtime.schemas import ServiceState

def test_memory_manager_service_lifecycle():
    manager = MemoryManager()
    
    # 1. State machine transition check
    assert manager.state() == ServiceState.CREATED
    
    manager.initialize()
    assert manager.state() == ServiceState.INITIALIZING
    
    manager.start()
    assert manager.state() == ServiceState.RUNNING
    
    # Check health reports metrics
    health = manager.health()
    assert health.status == "RUNNING"
    assert health.metrics.memory_usage == 0
    
    # 2. Store operations check
    rec = MemoryRecord(
        id="m-1",
        timestamp=time.time(),
        source=MemoryProvenance.user,
        tags=["core"],
        payload={"value": "persistent"}
    )
    
    events_triggered = []
    manager.bus.subscribe(lambda ev: events_triggered.append(ev))
    
    manager.store(rec)
    
    # Assert tag-based indices
    indexed = manager.index.get_by_tag("core")
    assert len(indexed) == 1
    assert indexed[0].id == "m-1"
    
    # Assert bus events
    assert len(events_triggered) == 1
    assert events_triggered[0].event_type == "memory_created"
    
    # 3. Retrieve validation
    res = manager.retrieve(MemoryQuery(tags=["core"]))
    assert len(res) == 1
    assert res[0].payload["value"] == "persistent"
    
    # Stop manager
    manager.stop()
    assert manager.state() == ServiceState.STOPPED
