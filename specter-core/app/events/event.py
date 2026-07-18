from app.events.schemas import Event

class SystemGenericEvent(Event):
    """Fallback standard event class containing general payload details."""
    event_type: str = "system.generic"
    message: str = ""

class MemoryCreatedEvent(Event):
    """Triggered when a MemoryRecord is saved."""
    event_type: str = "memory.created"
    memory_id: str
    store_type: str

class PerceptionSensorEvent(Event):
    """Triggered when a sensor registers updates."""
    event_type: str = "perception.sensor"
    sensor_name: str
    data_summary: str
