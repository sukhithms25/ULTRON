from typing import Dict, Optional
from app.cognitive.providers.base import BaseProvider
from app.cognitive.planner import CognitivePlanner
from app.cognitive.session import CognitiveSession

class CognitiveManager:
    """
    Coordinates AI Provider registration, planning strategies registration,
    and initialization of active reasoning sessions.
    """

    def __init__(self):
        self.providers: Dict[str, BaseProvider] = {}
        self.planners: Dict[str, CognitivePlanner] = {}
        self.active_provider_name: Optional[str] = None
        self.sessions: Dict[str, CognitiveSession] = {}

    def register_provider(self, name: str, provider: BaseProvider) -> None:
        """Registers a swappable AI provider client instance."""
        self.providers[name] = provider
        # Automatically make it active if it is the first one registered
        if not self.active_provider_name:
            self.active_provider_name = name

    def register_planner(self, name: str, planner: CognitivePlanner) -> None:
        """Registers a task-decomposition and strategy selection planner."""
        self.planners[name] = planner

    def set_active_provider(self, name: str) -> None:
        """Configures the current active inference engine."""
        if name in self.providers:
            self.active_provider_name = name
        else:
            raise KeyError(f"Provider '{name}' is not registered.")

    def get_active_provider(self) -> Optional[BaseProvider]:
        """Exposes the active AI provider client instance."""
        if self.active_provider_name:
            return self.providers.get(self.active_provider_name)
        return None

    def create_session(self, session_id: str, token_budget: int = 4096) -> CognitiveSession:
        """Creates and tracks a new active reasoning session."""
        session = CognitiveSession(session_id=session_id, token_budget=token_budget)
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[CognitiveSession]:
        """Retrieves a reasoning session by its ID."""
        return self.sessions.get(session_id)
