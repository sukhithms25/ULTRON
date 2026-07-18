from abc import ABC, abstractmethod
from typing import Callable, Any, Dict, List
from .types import EventType
from app.utils.logging import get_logger

logger = get_logger("app.events.bus")

class EventBus(ABC):
    """
    Interface for dispatching and subscribing to system telemetry and lifecycle events.
    """
    @abstractmethod
    def publish(self, event_type: EventType, payload: Any) -> None:
        pass

    @abstractmethod
    def subscribe(self, event_type: EventType, callback: Callable[[Any], None]) -> None:
        pass

class InMemoryEventBus(EventBus):
    """
    Standard synchronous local subscriber broker.
    """
    def __init__(self):
        self._listeners: Dict[EventType, List[Callable[[Any], None]]] = {
            t: [] for t in EventType
        }

    def publish(self, event_type: EventType, payload: Any) -> None:
        logger.info(f"Event Dispatched: [{event_type}] - {payload}")
        for listener in self._listeners.get(event_type, []):
            try:
                listener(payload)
            except Exception as e:
                logger.error(f"Error executing listener for {event_type}: {e}")

    def subscribe(self, event_type: EventType, callback: Callable[[Any], None]) -> None:
        if event_type in self._listeners:
            self._listeners[event_type].append(callback)
            logger.debug(f"Subscribed callback to event type: {event_type}")
