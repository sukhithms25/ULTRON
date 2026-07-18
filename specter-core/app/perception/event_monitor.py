from typing import Dict, Any, Callable
from app.perception.sensor import BaseSensor

class EventMonitor:
    """Orchestrates event bindings and async triggers on event-driven sensors."""

    def __init__(self):
        self.event_sensors: Dict[str, BaseSensor] = {}

    def monitor_sensor(self, name: str, sensor: BaseSensor, publish_callback: Callable[..., None]) -> None:
        """Configures event callbacks on event-driven sensors."""
        self.event_sensors[name] = sensor
        # Check if sensor has set_event_listener method
        if hasattr(sensor, "set_event_listener"):
            sensor.set_event_listener(publish_callback)
