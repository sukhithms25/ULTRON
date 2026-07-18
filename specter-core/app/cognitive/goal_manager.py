from typing import Dict, Any, List

class GoalManager:
    """Manages active hierarchies of high-level goals and execution states."""

    def __init__(self):
        self.goals: Dict[str, Dict[str, Any]] = {}

    def create_goal(self, goal_id: str, description: str, complexity: str = "low") -> Dict[str, Any]:
        """Registers a new goal entry with state tracker details."""
        goal = {
            "id": goal_id,
            "description": description,
            "complexity": complexity,
            "status": "pending",
            "subtasks": []
        }
        self.goals[goal_id] = goal
        return goal

    def add_subtask(self, goal_id: str, task_name: str) -> None:
        """Appends a child task validation to registered goal."""
        if goal_id in self.goals:
            self.goals[goal_id]["subtasks"].append({
                "name": task_name,
                "status": "pending"
            })

    def get_goal(self, goal_id: str) -> List[Dict[str, Any]]:
        """Returns goal state profile."""
        return self.goals.get(goal_id, {})
