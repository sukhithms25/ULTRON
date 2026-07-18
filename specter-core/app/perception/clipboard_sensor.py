from typing import Optional, Callable
from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class ClipboardSensor(BaseSensor):
    """Observes system clipboard state changes (event-driven)."""

    def __init__(self, priority: str = "LOW"):
        super().__init__("ClipboardSensor", priority)
        self._listener: Optional[Callable[[Observation], None]] = None

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def set_event_listener(self, callback: Callable[[Observation], None]) -> None:
        """Sets the event publisher subscription callback."""
        self._listener = callback

    def trigger_mock_event(self, text: str) -> None:
        """Simulates an OS clipboard update event."""
        if self._is_active and self._listener:
            obs = self.create_observation({"clipboard_text": text})
            self._listener(obs)

    def sense(self) -> Observation:
        # Fallback polling capture
        return self.create_observation({"clipboard_text": "Mock clipboard text"})

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="ClipboardSensor",
            capabilities=["clipboard_content_tracking"],
            priority=self._priority,
            supports_polling=True,
            supports_events=True,
            active=self.is_active()
        )
