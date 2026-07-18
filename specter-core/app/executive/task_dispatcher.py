from typing import Dict, Any, Callable
from app.executive.schemas import ActionRequest, ActionResult

class TaskDispatcher:
    """Dispatches approved ActionRequests to correct executor slots."""

    def __init__(self):
        self.executors: Dict[str, Callable[[ActionRequest], ActionResult]] = {}

    def register_executor(self, tool_name: str, handler: Callable[[ActionRequest], ActionResult]) -> None:
        """Binds a tool executor handler."""
        self.executors[tool_name.lower()] = handler

    def dispatch(self, request: ActionRequest) -> ActionResult:
        """Invokes registered tool handler."""
        tool = request.tool.lower()
        if tool in self.executors:
            return self.executors[tool](request)
        
        # Fallback default mock result
        return ActionResult(
            status="success",
            data={"output": f"Executed tool {request.tool} with mock handler."}
        )
