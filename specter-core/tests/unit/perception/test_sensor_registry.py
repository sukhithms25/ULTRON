import pytest
from app.perception.sensor_registry import SensorRegistry
from app.perception.filesystem_sensor import FilesystemSensor
from app.perception.git_sensor import GitSensor
from app.perception.exceptions import SensorInitializationException

def test_registry_lifecycle():
    registry = SensorRegistry()
    fs = FilesystemSensor()
    git = GitSensor()
    
    registry.register(fs)
    registry.register(git)
    
    assert registry.get_sensor("FilesystemSensor") == fs
    assert len(registry.list_sensors()) == 2
    
    # Asserting registering duplicate raises Exception
    with pytest.raises(SensorInitializationException):
        registry.register(fs)
        
    registry.enable_sensor("FilesystemSensor")
    assert fs.is_active() is True
    
    registry.disable_sensor("FilesystemSensor")
    assert fs.is_active() is False
    
    registry.unregister("FilesystemSensor")
    assert registry.get_sensor("FilesystemSensor") is None
