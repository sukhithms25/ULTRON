import pytest
import time
from app.perception.aggregator import PerceptionAggregator
from app.perception.schemas import Observation, ObservationState

def test_aggregator_receives_and_builds():
    agg = PerceptionAggregator()
    
    # Send filesystem observation
    obs_fs = Observation(
        id="obs-fs",
        sensor_name="FilesystemSensor",
        timestamp=time.time(),
        payload={"open_workspace": "E:\\BUILD\\ULTRON\\project"}
    )
    
    agg.receive_observation(obs_fs)
    assert obs_fs.state == ObservationState.AGGREGATED
    
    # Send git branch observation
    obs_git = Observation(
        id="obs-git",
        sensor_name="GitSensor",
        timestamp=time.time(),
        payload={"current_branch": "dev"}
    )
    agg.receive_observation(obs_git)
    
    # Build WorldState snapshot
    snapshot = agg.build_snapshot()
    assert snapshot.open_workspace == "E:\\BUILD\\ULTRON\\project"
    assert snapshot.git_branch == "dev"
    assert snapshot.env_vars == {}
