from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class EditorSensor(BaseSensor):
    """Observes editor active workspace and cursor metrics (polling)."""

    def __init__(self, priority: str = "MEDIUM"):
        super().__init__("EditorSensor", priority)

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def sense(self) -> Observation:
        # Mock active editor context telemetry
        payload = {
            "active_file": "E:\\BUILD\\ULTRON\\README.md",
            "cursor_line": 1
        }
        return self.create_observation(payload)

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="EditorSensor",
            capabilities=["active_file_tracking", "editor_cursor_tracking"],
            priority=self._priority,
            supports_polling=True,
            supports_events=False,
            active=self.is_active()
        )
