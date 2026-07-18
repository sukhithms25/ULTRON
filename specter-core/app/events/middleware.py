from abc import ABC, abstractmethod
from typing import List, Dict
from app.events.schemas import EventEnvelope, EventState
from app.events.exceptions import EventException

class EventMiddleware(ABC):
    """Abstract base for event publishing pipeline interceptors."""

    @abstractmethod
    def process(self, envelope: EventEnvelope) -> None:
        """Processes event envelope, modifying headers or raising errors on invalid state."""
        pass


class ValidationMiddleware(EventMiddleware):
    """Asserts that the event envelope contains mandatory identifiers and trace tokens."""

    def process(self, envelope: EventEnvelope) -> None:
        if not envelope.event_id:
            raise EventException("Event envelope missing mandatory 'event_id'")
        if not envelope.trace_id:
            raise EventException("Event envelope missing mandatory 'trace_id'")
        if not envelope.span_id:
            raise EventException("Event envelope missing mandatory 'span_id'")


class LoggingMiddleware(EventMiddleware):
    """Tracks published event occurrences."""

    def __init__(self):
        self.logs: List[str] = []

    def process(self, envelope: EventEnvelope) -> None:
        self.logs.append(f"PUBLISH: {envelope.event.event_type} (id={envelope.event_id})")


class MetricsMiddleware(EventMiddleware):
    """Aggregates event volumes by category."""

    def __init__(self):
        self.counts: Dict[str, int] = {}

    def process(self, envelope: EventEnvelope) -> None:
        etype = envelope.event.event_type
        self.counts[etype] = self.counts.get(etype, 0) + 1
