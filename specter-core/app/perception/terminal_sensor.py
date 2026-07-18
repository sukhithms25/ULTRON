from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata, Observation

class TerminalSensor(BaseSensor):
    """Monitors shell outputs and command histories (polling)."""

    def __init__(self, priority: str = "MEDIUM"):
        super().__init__("TerminalSensor", priority)

    def start(self) -> None:
        super().start()

    def stop(self) -> None:
        super().stop()

    def sense(self) -> Observation:
        # Mock terminal session telemetry
        payload = {
            "last_command": "git status",
            "active_terminal_count": 1
        }
        return self.create_observation(payload)

    def metadata(self) -> SensorMetadata:
        return SensorMetadata(
            name="TerminalSensor",
            capabilities=["shell_command_tracking", "active_terminals"],
            priority=self._priority,
            supports_polling=True,
            supports_events=False,
            active=self.is_active()
        )
