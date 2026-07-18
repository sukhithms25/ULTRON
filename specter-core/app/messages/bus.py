from abc import ABC, abstractmethod
from typing import Callable, Dict
from .types import Command, Query, Event, Response, Error, Notification
from app.utils.logging import get_logger

logger = get_logger("app.messages.bus")

class MessageBus(ABC):
    """
    Contract interface for message-driven communication between kernel services.
    """
    @abstractmethod
    def send_command(self, command: Command) -> Response:
        pass

    @abstractmethod
    def send_query(self, query: Query) -> Response:
        pass

    @abstractmethod
    def publish_event(self, event: Event) -> None:
        pass

    @abstractmethod
    def register_command_handler(self, command_name: str, handler: Callable[[Command], Response]) -> None:
        pass

    @abstractmethod
    def register_query_handler(self, query_name: str, handler: Callable[[Query], Response]) -> None:
        pass

class ServiceMessageBus(MessageBus):
    """
    In-memory message router for Command and Query handlers.
    """
    def __init__(self):
        self._command_handlers: Dict[str, Callable[[Command], Response]] = {}
        self._query_handlers: Dict[str, Callable[[Query], Response]] = {}

    def register_command_handler(self, command_name: str, handler: Callable[[Command], Response]) -> None:
        self._command_handlers[command_name] = handler
        logger.info(f"Registered Command Handler: '{command_name}'")

    def register_query_handler(self, query_name: str, handler: Callable[[Query], Response]) -> None:
        self._query_handlers[query_name] = handler
        logger.info(f"Registered Query Handler: '{query_name}'")

    def send_command(self, command: Command) -> Response:
        logger.info(f"Dispatching Command message: '{command.name}'")
        if command.name not in self._command_handlers:
            raise ValueError(f"No handler registered for command: '{command.name}'")
        return self._command_handlers[command.name](command)

    def send_query(self, query: Query) -> Response:
        logger.info(f"Dispatching Query message: '{query.query_name}'")
        if query.query_name not in self._query_handlers:
            raise ValueError(f"No handler registered for query: '{query.query_name}'")
        return self._query_handlers[query.query_name](query)

    def publish_event(self, event: Event) -> None:
        logger.info(f"Publishing Message Event: [{event.event_type}]")
