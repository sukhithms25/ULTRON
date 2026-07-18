from typing import List, Callable, Dict, Any
from app.executive.exceptions import RollbackFailedException
from app.utils.logging import get_logger

logger = get_logger("app.executive.rollback")

class RollbackEngine:
    """Manages transactional history of executed actions and applies compensations."""

    def __init__(self):
        # Stack of tuples containing action ID and its associated compensating function
        self.rollback_stack: List[tuple[str, Callable[[], Any]]] = []

    def register_rollback(self, action_id: str, compensation_func: Callable[[], Any]) -> None:
        """Pushes a compensating action onto the stack."""
        self.rollback_stack.append((action_id, compensation_func))
        logger.info(f"Registered rollback compensation for action: '{action_id}'")

    def execute_rollback(self) -> None:
        """Executes rollback stack in LIFO order."""
        if not self.rollback_stack:
            logger.info("No actions on the rollback stack. Skipping.")
            return

        logger.warning(f"Triggering execution rollback for {len(self.rollback_stack)} actions...")
        # Rollback in reverse chronological order
        while self.rollback_stack:
            action_id, compensation_func = self.rollback_stack.pop()
            try:
                logger.info(f"Executing compensation for action: '{action_id}'")
                compensation_func()
            except Exception as e:
                # Catching any failure during rollback raises RollbackFailedException
                raise RollbackFailedException(
                    f"Rollback compensation failed for action '{action_id}': {e}"
                )
        logger.info("Rollback completed successfully.")

    def clear(self) -> None:
        """Clears active rollback history."""
        self.rollback_stack.clear()
