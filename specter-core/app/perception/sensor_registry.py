from typing import Dict, List, Optional
from app.perception.sensor import BaseSensor
from app.perception.schemas import SensorMetadata
from app.perception.exceptions import SensorInitializationException

class SensorRegistry:
    """Manages sensor discovery and lifecycle enabling/disabling."""

    def __init__(self):
        self._sensors: Dict[str, BaseSensor] = {}

    def register(self, sensor: BaseSensor) -> None:
        """Registers a sensor instance."""
        name = sensor.metadata().name
        if name in self._sensors:
            raise SensorInitializationException(f"Sensor '{name}' already registered.")
        self._sensors[name] = sensor

    def unregister(self, name: str) -> None:
        """Unregisters a sensor instance."""
        if name in self._sensors:
            sensor = self._sensors.pop(name)
            if sensor.is_active():
                sensor.stop()

    def get_sensor(self, name: str) -> Optional[BaseSensor]:
        """Retrieves registered sensor by name."""
        return self._sensors.get(name)

    def list_sensors(self) -> List[BaseSensor]:
        """Lists all registered sensor instances."""
        return list(self._sensors.values())

    def get_metadata(self) -> List[SensorMetadata]:
        """Compiles active metadata lists."""
        return [s.metadata() for s in self._sensors.values()]

    def enable_sensor(self, name: str) -> None:
        """Starts a sensor."""
        sensor = self.get_sensor(name)
        if not sensor:
            raise SensorInitializationException(f"Sensor '{name}' not found.")
        if not sensor.is_active():
            sensor.start()

    def disable_sensor(self, name: str) -> None:
        """Stops a sensor."""
        sensor = self.get_sensor(name)
        if not sensor:
            raise SensorInitializationException(f"Sensor '{name}' not found.")
        if sensor.is_active():
            sensor.stop()
