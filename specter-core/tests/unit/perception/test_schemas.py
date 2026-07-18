import pytest
from pydantic import ValidationError
from app.perception.schemas import ObservationState, SensorMetadata, Observation, WorldState

def test_sensor_metadata():
    meta = SensorMetadata(
        name="GitSensor",
        capabilities=["repository_status"],
        priority="HIGH",
        supports_polling=True,
        supports_events=False
    )
    assert meta.name == "GitSensor"
    assert "repository_status" in meta.capabilities

def test_observation_lifecycle():
    obs = Observation(
        id="obs-1",
        sensor_name="GitSensor",
        timestamp=1718223000.0,
        payload={"branch": "main"}
    )
    assert obs.state == ObservationState.CREATED
    
def test_world_state_immutability():
    state = WorldState(
        timestamp=1718223000.0,
        git_branch="main",
        git_modified_files=[],
        open_workspace="E:\\BUILD\\ULTRON",
        active_file=None,
        clipboard_text=None,
        focused_window_title=None,
        notifications=[],
        env_vars={"OS": "windows"}
    )
    assert state.git_branch == "main"
    
    # Asserting that mutating the frozen Pydantic model raises AttributeError or ValidationError
    with pytest.raises((ValidationError, AttributeError)):
        state.git_branch = "dev"
