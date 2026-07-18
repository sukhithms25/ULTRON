from typing import List, Dict, Any
from app.executive.schemas import ActionRequest, ActionState
from app.utils.logging import get_logger

logger = get_logger("app.executive.scheduler")

class ToolScheduler:
    """Schedules tool operations based on priorities and policies."""

    def __init__(self):
        self.queue: List[ActionRequest] = []
        self.running_actions: Dict[str, ActionRequest] = {}

    def enqueue(self, request: ActionRequest) -> None:
        """Pushes request onto active scheduling queue."""
        request.state = ActionState.QUEUED
        self.queue.append(request)
        logger.info(f"Enqueued action request '{request.id}' for tool '{request.tool}'")

    def schedule_next(self) -> ActionRequest:
        """Pops next action request from queue."""
        if not self.queue:
            raise IndexError("Queue is empty.")
        request = self.queue.pop(0)
        request.state = ActionState.SCHEDULED
        self.running_actions[request.id] = request
        return request

    def complete_action(self, action_id: str, success: bool = True) -> None:
        """Cleans up active task tracker once tool execution terminates."""
        if action_id in self.running_actions:
            req = self.running_actions.pop(action_id)
            req.state = ActionState.COMPLETED if success else ActionState.FAILED
