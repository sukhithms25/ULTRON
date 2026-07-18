from typing import List, Callable
from app.perception.schemas import Observation, ObservationState

class ObservationBus:
    """Decoupled observation message broker enabling event subscriptions."""

    def __init__(self):
        self._subscribers: List[Callable[[Observation], None]] = []

    def subscribe(self, callback: Callable[[Observation], None]) -> None:
        """Registers a listener callback."""
        self._subscribers.append(callback)

    def publish(self, observation: Observation) -> None:
        """Publishes an observation to all registered subscribers."""
        observation.state = ObservationState.COLLECTED
        for callback in self._subscribers:
            try:
                callback(observation)
            except Exception:
                # Subscriptions failures must not block the publishing stream
                pass
