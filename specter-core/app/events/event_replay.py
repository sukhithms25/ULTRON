from typing import List
from app.events.schemas import EventEnvelope
from app.events.event_handler import EventHandler

class EventReplayStore:
    """Historical logs cache for debugging and deterministic testing runs."""

    def __init__(self):
        self._history: List[EventEnvelope] = []

    def record(self, envelope: EventEnvelope) -> None:
        """Saves a copy of the published event envelope."""
        self._history.append(envelope.model_copy(deep=True))

    def replay(self, handler: EventHandler) -> None:
        """Replays all history events to a handler."""
        for env in self._history:
            if handler.handles(env.event.event_type):
                handler.handle(env)

    def replay_since(self, handler: EventHandler, timestamp: float) -> None:
        """Replays history events published since timestamp."""
        for env in self._history:
            if env.timestamp >= timestamp and handler.handles(env.event.event_type):
                handler.handle(env)

    def replay_range(self, handler: EventHandler, start_time: float, end_time: float) -> None:
        """Replays history events published within timestamp range."""
        for env in self._history:
            if start_time <= env.timestamp <= end_time and handler.handles(env.event.event_type):
                handler.handle(env)
