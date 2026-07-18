from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class GitSensor(BaseSensor):
    """Observes git repository details (polling)."""

    def __init__(self, priority: str = "HIGH"):
        super().__init__("GitSensor", priority)

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def sense(self) -> Observation:
        # Mock git status telemetry
        payload = {
            "current_branch": "main",
            "modified_files": ["specter-core/app/perception/sensor.py"]
        }
        return self.create_observation(payload)

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="GitSensor",
            capabilities=["git_branch_tracking", "git_diff_metrics"],
            priority=self._priority,
            supports_polling=True,
            supports_events=False,
            active=self.is_active()
        )
