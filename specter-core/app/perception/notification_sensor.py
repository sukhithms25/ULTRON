from typing import Optional, Callable
from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class NotificationSensor(BaseSensor):
    """Observes operating system desktop notification states (event-driven)."""

    def __init__(self, priority: str = "MEDIUM"):
        super().__init__("NotificationSensor", priority)
        self._listener: Optional[Callable[[Observation], None]] = None

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def set_event_listener(self, callback: Callable[[Observation], None]) -> None:
        """Sets the event publisher subscription callback."""
        self._listener = callback

    def trigger_mock_event(self, message: str) -> None:
        """Simulates a desktop alert notification event."""
        if self._is_active and self._listener:
            obs = self.create_observation({"notification": message})
            self._listener(obs)

    def sense(self) -> Observation:
        # Fallback polling capture
        return self.create_observation({"notification": "New System Update Available"})

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="NotificationSensor",
            capabilities=["desktop_notifications_tracking"],
            priority=self._priority,
            supports_polling=True,
            supports_events=True,
            active=self.is_active()
        )
