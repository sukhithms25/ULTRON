from typing import List, Dict, Any, Optional
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"

class Goal:
    def __init__(self, goal_id: str, description: str):
        self.id = goal_id
        self.description = description
        self.metadata: Dict[str, Any] = {}

class Task:
    def __init__(
        self,
        task_id: str,
        goal_id: str,
        name: str,
        tool: str,
        arguments: Dict[str, Any] = None,
        priority: int = 1,
        deadline: Optional[float] = None,
        dependencies: List[str] = None,
        owner_agent: Optional[str] = None
    ):
        self.id = task_id
        self.goal_id = goal_id
        self.name = name
        self.tool = tool
        self.arguments = arguments or {}
        self.priority = priority
        self.deadline = deadline
        self.dependencies = dependencies or []
        self.owner_agent = owner_agent
        self.status = TaskStatus.PENDING
        self.retry_count = 0
        self.metadata: Dict[str, Any] = {}
