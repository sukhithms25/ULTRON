from abc import ABC, abstractmethod
from app.events.schemas import EventEnvelope

class EventHandler(ABC):
    """Abstract receiver contract representing all event subscription consumers."""

    @abstractmethod
    def handles(self, event_type: str) -> bool:
        """Returns True if this handler accepts the event_type."""
        pass

    @abstractmethod
    def handle(self, envelope: EventEnvelope) -> None:
        """Executes handler logic on the dispatched event envelope."""
        pass
