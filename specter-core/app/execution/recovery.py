from abc import ABC, abstractmethod
from typing import Dict, Any
from app.tasks import Task
from app.utils.logging import get_logger

logger = get_logger("app.execution.recovery")

class RecoveryEngine(ABC):
    """
    Contract interface for handling errors, retrying tasks, or escalating.
    """
    @abstractmethod
    def handle_failure(self, task: Task, error_details: dict) -> str:
        """
        Decides recovery course of action: 'retry', 'alternate_tool', 'escalate', or 'abort'.
        """
        pass

class SimpleRecoveryEngine(RecoveryEngine):
    """
    Standard policy-driven recovery engine.
    """
    def __init__(self, max_retries: int = 2):
        self.max_retries = max_retries

    def handle_failure(self, task: Task, error_details: dict) -> str:
        logger.warning(f"Error handling failure for task: '{task.name}' ({task.id})")
        
        if task.retry_count < self.max_retries:
            task.retry_count += 1
            logger.info(f"Policy Selection: RETRY (Count: {task.retry_count}/{self.max_retries})")
            return "retry"
            
        # Try alternate tool if first one fails repeatedly
        if task.arguments.get("fallback_tool"):
            alt_tool = task.arguments["fallback_tool"]
            logger.info(f"Policy Selection: SWAP_TOOL (Alternate: '{alt_tool}')")
            task.tool = alt_tool
            task.retry_count = 0  # reset for new tool run
            return "alternate_tool"
            
        logger.error("Policy Selection: ESCALATE (Max retries exceeded with no fallback tool options).")
        return "escalate"
