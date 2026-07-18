from enum import Enum
from abc import ABC, abstractmethod
from app.utils.logging import get_logger

logger = get_logger("app.core.agent")

class AgentState(str, Enum):
    CREATED = "CREATED"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    STOPPED = "STOPPED"
    SHUTDOWN = "SHUTDOWN"

class Agent(ABC):
    """
    Abstract Base Class for Specter AI autonomous agents.
    """
    def __init__(self, agent_id: str, name: str):
        self.id = agent_id
        self.name = name
        self._state = AgentState.CREATED
        logger.info(f"Agent '{self.name}' ({self.id}) instantiated in state: {self._state}")

    @property
    def state(self) -> AgentState:
        return self._state

    def transition_to(self, new_state: AgentState) -> None:
        """
        Transitions the agent to a new state and logs the change.
        """
        logger.info(f"Agent '{self.name}' transitioning state: {self._state} -> {new_state}")
        self._state = new_state

    @abstractmethod
    def initialize(self) -> None:
        pass

    @abstractmethod
    def run(self) -> None:
        pass

    @abstractmethod
    def pause(self) -> None:
        pass

    @abstractmethod
    def resume(self) -> None:
        pass

    @abstractmethod
    def stop(self) -> None:
        pass

    @abstractmethod
    def shutdown(self) -> None:
        pass
