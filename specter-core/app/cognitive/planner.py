from typing import Dict, Any, List
from app.cognitive.schemas import ExecutionPlan

class CognitivePlanner:
    """
    Converts high-level goals and context states into cognitive reasoning strategies and plans.
    Does not execute tasks.
    """

    def __init__(self):
        self.strategies = {
            "simple": "A single sequential pass for straightforward queries.",
            "cot": "Chain-of-Thought decomposition for logical tasks.",
            "tree_of_thoughts": "Multi-path exploration and self-correction for complex engineering goals."
        }

    def select_strategy(self, goal: Dict[str, Any]) -> str:
        """Determines strategy based on goal characteristics."""
        complexity = goal.get("complexity", "low")
        if complexity == "high":
            return "tree_of_thoughts"
        elif complexity == "medium":
            return "cot"
        return "simple"

    def determine_depth(self, strategy: str) -> int:
        """Assigns planning depth metrics according to selected strategy."""
        if strategy == "tree_of_thoughts":
            return 5
        elif strategy == "cot":
            return 3
        return 1

    def select_reasoning_mode(self, strategy: str) -> str:
        """Selects reasoning mode tags."""
        if strategy == "tree_of_thoughts":
            return "exhaustive_reflection"
        return "standard"

    def decompose(self, goal: Dict[str, Any], strategy: str) -> List[Dict[str, Any]]:
        """Decomposes goals into logical reasoning plan steps."""
        goal_desc = goal.get("description", "")
        if strategy == "tree_of_thoughts":
            return [
                {"step_id": "1", "phase": "Exploration", "goal": f"Propose candidate steps for: {goal_desc}"},
                {"step_id": "2", "phase": "Refinement", "goal": "Verify proposals for logical errors"},
                {"step_id": "3", "phase": "Selection", "goal": "Compile final plan list"}
            ]
        elif strategy == "cot":
            return [
                {"step_id": "1", "phase": "Reasoning", "goal": f"Deconstruct logic steps for: {goal_desc}"},
                {"step_id": "2", "phase": "Synthesis", "goal": "Produce final outputs"}
            ]
        return [
            {"step_id": "1", "phase": "DirectAnswer", "goal": f"Directly address: {goal_desc}"}
        ]

    def formulate_plan(self, goal_id: str, goal: Dict[str, Any], target_model: str) -> ExecutionPlan:
        """Generates an ExecutionPlan model for the reasoning engine."""
        strategy = self.select_strategy(goal)
        steps = self.decompose(goal, strategy)
        
        return ExecutionPlan(
            id=goal_id,
            strategy=strategy,
            steps=steps,
            target_model=target_model
        )
