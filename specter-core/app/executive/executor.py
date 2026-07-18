from abc import ABC, abstractmethod
from app.executive.schemas import ActionRequest, ActionResult

class BaseExecutor(ABC):
    """Abstract base executor defining contracts for executing tool actions."""

    @abstractmethod
    def execute(self, request: ActionRequest) -> ActionResult:
        """Run execution on the host machine."""
        pass

class MockExecutor(BaseExecutor):
    """Fallback mock executor that conforms to the BaseExecutor interface."""

    def execute(self, request: ActionRequest) -> ActionResult:
        # Mock execution logic; throws NotImplementedError for actual system actions during Phase 5 architecture
        if request.parameters.get("fail_flag"):
            return ActionResult(status="failure", error="Mock failure triggered.")
        return ActionResult(
            status="success",
            data={"output": f"Mock executed {request.tool} successfully."}
        )
