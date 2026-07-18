from typing import List, Optional
from app.perception.sensor import BaseSensor
from app.perception.sensor_registry import SensorRegistry
from app.perception.observation_bus import ObservationBus
from app.perception.aggregator import PerceptionAggregator
from app.perception.event_monitor import EventMonitor
from app.perception.schemas import WorldState, SensorMetadata

class PerceptionManager:
    """Manages sensor lifecycles, schedules polling runs, and exposes latest WorldState."""

    def __init__(
        self,
        registry: SensorRegistry,
        bus: ObservationBus,
        aggregator: PerceptionAggregator,
        event_monitor: Optional[EventMonitor] = None
    ):
        self.registry = registry
        self.bus = bus
        self.aggregator = aggregator
        self.event_monitor = event_monitor or EventMonitor()
        
        # Subscribe aggregator to observation bus
        self.bus.subscribe(self.aggregator.receive_observation)

    def initialize(self) -> None:
        """Initializes and registers sensors."""
        # Setup listeners for event-driven sensors
        for sensor in self.registry.list_sensors():
            meta = sensor.metadata()
            if meta.supports_events:
                # Bind sensor events to publish on the observation bus
                self.event_monitor.monitor_sensor(
                    meta.name, 
                    sensor, 
                    self.bus.publish
                )
            
            # Start the sensor
            self.registry.enable_sensor(meta.name)

    def shutdown(self) -> None:
        """Gracefully stops all active sensors."""
        for sensor in self.registry.list_sensors():
            if sensor.is_active():
                self.registry.disable_sensor(sensor.metadata().name)

    def poll_all(self) -> None:
        """Triggers polling cycle on all polling-capable active sensors."""
        for sensor in self.registry.list_sensors():
            meta = sensor.metadata()
            if meta.active and meta.supports_polling:
                try:
                    obs = sensor.sense()
                    self.bus.publish(obs)
                except Exception:
                    # Individual sensor poll errors should be caught and isolated
                    pass

    def get_world_state(self) -> WorldState:
        """Retrieves the latest aggregated WorldState snapshot."""
        return self.aggregator.build_snapshot()
