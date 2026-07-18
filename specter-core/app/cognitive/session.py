import uuid
from typing import Dict, Any, List
from app.cognitive.schemas import ReasoningSession, Conversation

class CognitiveSession:
    """Manages reasoning session lifecycles and historical context compilation."""

    def __init__(self, session_id: str = None, token_budget: int = 4096):
        self.session_id = session_id or str(uuid.uuid4())
        self.session_model = ReasoningSession(
            session_id=self.session_id,
            conversation=Conversation(),
            active_goals=[],
            token_budget=token_budget
        )

    def add_active_goal(self, goal: Dict[str, Any]) -> None:
        """Appends active goals to the session context tracker."""
        self.session_model.active_goals.append(goal)

    def get_conversation(self) -> Conversation:
        """Retrieves active conversation model."""
        return self.session_model.conversation

    def update_budget(self, token_budget: int) -> None:
        """Configures session token capacity settings."""
        self.session_model.token_budget = token_budget
