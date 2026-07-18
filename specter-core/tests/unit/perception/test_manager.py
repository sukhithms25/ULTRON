import pytest
from app.perception.manager import PerceptionManager
from app.perception.sensor_registry import SensorRegistry
from app.perception.observation_bus import ObservationBus
from app.perception.aggregator import PerceptionAggregator
from app.perception.filesystem_sensor import FilesystemSensor
from app.perception.clipboard_sensor import ClipboardSensor

def test_perception_manager_lifecycle():
    registry = SensorRegistry()
    bus = ObservationBus()
    aggregator = PerceptionAggregator()
    
    fs = FilesystemSensor()
    clip = ClipboardSensor()
    
    registry.register(fs)
    registry.register(clip)
    
    manager = PerceptionManager(registry, bus, aggregator)
    manager.initialize()
    
    assert fs.is_active() is True
    assert clip.is_active() is True
    
    # Run polling loop
    manager.poll_all()
    
    # Retrieve WorldState snapshot
    state = manager.get_world_state()
    assert state.open_workspace == "E:\\BUILD\\ULTRON"
    
    # Trigger event on clipboard sensor
    clip.trigger_mock_event("Copied code")
    
    # Retrieve updated WorldState snapshot
    state_updated = manager.get_world_state()
    assert state_updated.clipboard_text == "Copied code"
    
    manager.shutdown()
    assert fs.is_active() is False
    assert clip.is_active() is False
