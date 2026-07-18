from typing import Optional, Callable
from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class WindowSensor(BaseSensor):
    """Observes operating system window focus updates (event-driven)."""

    def __init__(self, priority: str = "MEDIUM"):
        super().__init__("WindowSensor", priority)
        self._listener: Optional[Callable[[Observation], None]] = None

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def set_event_listener(self, callback: Callable[[Observation], None]) -> None:
        """Sets the event publisher subscription callback."""
        self._listener = callback

    def trigger_mock_event(self, window_title: str) -> None:
        """Simulates an OS focus change event."""
        if self._is_active and self._listener:
            obs = self.create_observation({"focused_window_title": window_title})
            self._listener(obs)

    def sense(self) -> Observation:
        # Fallback polling capture
        return self.create_observation({"focused_window_title": "Visual Studio Code"})

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="WindowSensor",
            capabilities=["focused_window_tracking"],
            priority=self._priority,
            supports_polling=True,
            supports_events=True,
            active=self.is_active()
        )
