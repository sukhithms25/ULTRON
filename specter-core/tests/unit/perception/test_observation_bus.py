import pytest
import time
from app.perception.observation_bus import ObservationBus
from app.perception.schemas import Observation, ObservationState

def test_observation_bus_publish():
    bus = ObservationBus()
    tracker = []
    
    bus.subscribe(lambda obs: tracker.append(obs))
    
    obs = Observation(
        id="obs-1",
        sensor_name="GitSensor",
        timestamp=time.time(),
        payload={"branch": "main"}
    )
    
    bus.publish(obs)
    assert len(tracker) == 1
    assert tracker[0].id == "obs-1"
    assert tracker[0].state == ObservationState.COLLECTED
