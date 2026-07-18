from typing import List
from app.events.schemas import EventEnvelope, EventState

class DeadLetterQueue:
    """Stores event envelopes that failed to route or process after max retries."""

    def __init__(self):
        self._dead_envelopes: List[EventEnvelope] = []

    def push(self, envelope: EventEnvelope, reason: str) -> None:
        """Pushes envelope to dead letter storage, setting its state to DEAD_LETTERED."""
        envelope.state = EventState.DEAD_LETTERED
        envelope.metadata["dlq_reason"] = reason
        self._dead_envelopes.append(envelope)

    def pop_all(self) -> List[EventEnvelope]:
        """Pops and returns all dead-lettered envelopes."""
        envelopes = list(self._dead_envelopes)
        self._dead_envelopes.clear()
        return envelopes

    def size(self) -> int:
        """Returns DLQ volume size."""
        return len(self._dead_envelopes)
