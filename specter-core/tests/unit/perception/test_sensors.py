import pytest
from app.perception.filesystem_sensor import FilesystemSensor
from app.perception.clipboard_sensor import ClipboardSensor
from app.perception.schemas import ObservationState

def test_polling_sensor_filesystem():
    fs = FilesystemSensor()
    fs.start()
    assert fs.is_active() is True
    
    obs = fs.sense()
    assert obs.sensor_name == "FilesystemSensor"
    assert obs.state == ObservationState.CREATED
    assert obs.payload["open_workspace"] == "E:\\BUILD\\ULTRON"
    
    fs.stop()
    assert fs.is_active() is False

def test_event_sensor_clipboard():
    clip = ClipboardSensor()
    clip.start()
    
    tracker = []
    clip.set_event_listener(lambda obs: tracker.append(obs))
    
    clip.trigger_mock_event("Copied path")
    assert len(tracker) == 1
    assert tracker[0].payload["clipboard_text"] == "Copied path"
    
    clip.stop()
