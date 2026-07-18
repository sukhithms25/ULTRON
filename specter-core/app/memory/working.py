from typing import List, Dict, Any, Optional
from app.tasks import Task, Goal

class WorkingMemory:
    """
    Maintains the short-term working context for an active agent workspace.
    """
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.current_goal: Optional[Goal] = None
        self.current_task: Optional[Task] = None
        self.current_files: List[str] = []
        self.current_errors: List[str] = []
        self.current_plan: List[str] = []
        self.current_context: Dict[str, Any] = {}
        self.recent_events: List[Dict[str, Any]] = []

    def set_task(self, task: Task) -> None:
        self.current_task = task
        self.recent_events.append({
            "action": "set_task",
            "task_id": task.id,
            "tool": task.tool
        })

    def add_error(self, err: str) -> None:
        self.current_errors.append(err)
        self.recent_events.append({
            "action": "log_error",
            "message": err
        })

    def clear(self) -> None:
        self.current_goal = None
        self.current_task = None
        self.current_files.clear()
        self.current_errors.clear()
        self.current_plan.clear()
        self.current_context.clear()
        self.recent_events.clear()
