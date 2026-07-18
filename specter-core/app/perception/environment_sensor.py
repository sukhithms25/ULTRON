from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class EnvironmentSensor(BaseSensor):
    """Observes operating system environment variables (polling)."""

    def __init__(self, priority: str = "LOW"):
        super().__init__("EnvironmentSensor", priority)

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def sense(self) -> Observation:
        # Mock environment telemetry
        payload = {
            "OS": "windows",
            "USER": "sukhi"
        }
        return self.create_observation(payload)

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="EnvironmentSensor",
            capabilities=["env_vars_tracking"],
            priority=self._priority,
            supports_polling=True,
            supports_events=False,
            active=self.is_active()
        )
