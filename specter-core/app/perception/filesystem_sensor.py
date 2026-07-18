from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class FilesystemSensor(BaseSensor):
    """Monitors workspace directories (polling)."""

    def __init__(self, priority: str = "MEDIUM"):
        super().__init__("FilesystemSensor", priority)

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def sense(self) -> Observation:
        # Mock workspace directory state telemetry
        payload = {
            "open_workspace": "E:\\BUILD\\ULTRON",
            "workspace_files_count": 142
        }
        return self.create_observation(payload)

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="FilesystemSensor",
            capabilities=["workspace_directory_tracking", "file_indexing"],
            priority=self._priority,
            supports_polling=True,
            supports_events=False,
            active=self.is_active()
        )
