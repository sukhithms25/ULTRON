import time
from typing import List, Callable
from app.memory.schemas import MemoryEvent

class MemoryBus:
    """Orchestrates structured event publishing for memory mutations."""

    def __init__(self):
        self._listeners: List[Callable[[MemoryEvent], None]] = []

    def subscribe(self, callback: Callable[[MemoryEvent], None]) -> None:
        """Subscribes a listener to all memory event updates."""
        self._listeners.append(callback)

    def publish(self, event: MemoryEvent) -> None:
        """Publishes event to all active subscribers."""
        for callback in self._listeners:
            try:
                callback(event)
            except Exception:
                pass

    def publish_created(self, memory_id: str, mtype: str) -> None:
        self.publish(MemoryEvent(
            event_type="memory_created",
            timestamp=time.time(),
            memory_id=memory_id,
            payload={"memory_type": mtype}
        ))

    def publish_updated(self, memory_id: str, mtype: str) -> None:
        self.publish(MemoryEvent(
            event_type="memory_updated",
            timestamp=time.time(),
            memory_id=memory_id,
            payload={"memory_type": mtype}
        ))

    def publish_consolidated(self, memory_id: str, target_type: str) -> None:
        self.publish(MemoryEvent(
            event_type="memory_consolidated",
            timestamp=time.time(),
            memory_id=memory_id,
            payload={"target_type": target_type}
        ))

    def publish_expired(self, memory_id: str) -> None:
        self.publish(MemoryEvent(
            event_type="memory_expired",
            timestamp=time.time(),
            memory_id=memory_id
        ))

    def publish_deleted(self, memory_id: str) -> None:
        self.publish(MemoryEvent(
            event_type="memory_deleted",
            timestamp=time.time(),
            memory_id=memory_id
        ))
