from typing import List, Dict, Any
from app.executive.schemas import ActionRequest, ActionState, WorkflowState
from app.executive.exceptions import ExecutiveException

class WorkflowEngine:
    """Orchestrates execution plans and monitors state cycles."""

    def __init__(self):
        self.active_workflows: Dict[str, WorkflowState] = {}

    def start_workflow(self, graph_id: str, requests: List[ActionRequest]) -> WorkflowState:
        """Initializes a new execution graph tracking instance."""
        task_status = {req.id: "pending" for req in requests}
        state = WorkflowState(
            graph_id=graph_id,
            task_status=task_status,
            executed_steps=[]
        )
        self.active_workflows[graph_id] = state
        return state

    def update_step_status(self, graph_id: str, action_id: str, status: str) -> None:
        """Updates task state tracker during execution loops."""
        if graph_id in self.active_workflows:
            state = self.active_workflows[graph_id]
            if action_id in state.task_status:
                state.task_status[action_id] = status
                if status == "completed" and action_id not in state.executed_steps:
                    state.executed_steps.append(action_id)

    def get_workflow_state(self, graph_id: str) -> WorkflowState:
        """Retrieves active state profile."""
        if graph_id not in self.active_workflows:
            raise ExecutiveException(f"Workflow '{graph_id}' does not exist.")
        return self.active_workflows[graph_id]
