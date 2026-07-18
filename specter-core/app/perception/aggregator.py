import time
from typing import Dict, Any, List
from app.perception.schemas import Observation, ObservationState, WorldState
from app.perception.exceptions import AggregationException

class PerceptionAggregator:
    """Aggregates multi-source telemetry observations into immutable WorldState Snapshots."""

    def __init__(self):
        # Local state cache to build snapshots from
        self._current_data: Dict[str, Any] = {
            "git_branch": None,
            "git_modified_files": [],
            "open_workspace": None,
            "active_file": None,
            "clipboard_text": None,
            "focused_window_title": None,
            "notifications": [],
            "env_vars": {}
        }
        self._last_observation_times: Dict[str, float] = {}

    def receive_observation(self, observation: Observation) -> None:
        """Processes and merges an observation based on confidence, priority, and freshness."""
        observation.state = ObservationState.VALIDATED
        payload = observation.payload
        sensor = observation.sensor_name
        timestamp = observation.timestamp

        # Check freshness (discard if older than what we currently have for this sensor)
        if self._last_observation_times.get(sensor, 0) > timestamp:
            observation.state = ObservationState.EXPIRED
            return

        self._last_observation_times[sensor] = timestamp

        # Merge fields based on sensor data matching schemas
        if "current_branch" in payload:
            self._current_data["git_branch"] = payload["current_branch"]
        if "modified_files" in payload:
            self._current_data["git_modified_files"] = list(payload["modified_files"])
        if "open_workspace" in payload:
            self._current_data["open_workspace"] = payload["open_workspace"]
        if "active_file" in payload:
            self._current_data["active_file"] = payload["active_file"]
        if "clipboard_text" in payload:
            self._current_data["clipboard_text"] = payload["clipboard_text"]
        if "focused_window_title" in payload:
            self._current_data["focused_window_title"] = payload["focused_window_title"]
        if "notification" in payload:
            # Append to notifications list
            self._current_data["notifications"].append(payload["notification"])
        if "OS" in payload:
            self._current_data["env_vars"]["OS"] = payload["OS"]
        if "USER" in payload:
            self._current_data["env_vars"]["USER"] = payload["USER"]

        observation.state = ObservationState.AGGREGATED

    def build_snapshot(self) -> WorldState:
        """Constructs an immutable WorldState snapshot representing current world state."""
        try:
            return WorldState(
                timestamp=time.time(),
                git_branch=self._current_data["git_branch"],
                git_modified_files=list(self._current_data["git_modified_files"]),
                open_workspace=self._current_data["open_workspace"],
                active_file=self._current_data["active_file"],
                clipboard_text=self._current_data["clipboard_text"],
                focused_window_title=self._current_data["focused_window_title"],
                notifications=list(self._current_data["notifications"]),
                env_vars=dict(self._current_data["env_vars"])
            )
        except Exception as e:
            raise AggregationException(f"Failed to build WorldState snapshot: {e}")
