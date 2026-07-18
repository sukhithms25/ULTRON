from typing import List, Callable, Optional
from app.events.schemas import EventEnvelope, EventSource, EventPriority

class SubscriptionFilter:
    """Combines filter constraints (source, types, priorities, tags, custom lambdas) to match events."""

    def __init__(
        self,
        event_types: Optional[List[str]] = None,
        sources: Optional[List[EventSource]] = None,
        priorities: Optional[List[EventPriority]] = None,
        tags: Optional[List[str]] = None,
        predicate: Optional[Callable[[EventEnvelope], bool]] = None
    ):
        self.event_types = event_types
        self.sources = sources
        self.priorities = priorities
        self.tags = tags
        self.predicate = predicate

    def matches(self, envelope: EventEnvelope) -> bool:
        """Evaluates envelope headers against filter constraints."""
        if self.event_types and envelope.event.event_type not in self.event_types:
            return False
        if self.sources and envelope.source not in self.sources:
            return False
        if self.priorities and envelope.priority not in self.priorities:
            return False
        if self.tags:
            env_tags = envelope.metadata.get("tags", [])
            if not all(t in env_tags for t in self.tags):
                return False
        if self.predicate and not self.predicate(envelope):
            return False
        return True
