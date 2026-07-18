from abc import ABC, abstractmethod
from app.events.bus import EventBus
from app.events.types import EventType
from app.utils.logging import get_logger

logger = get_logger("app.execution.engine")

class ExecutionEngine(ABC):
    """
    Contract interface for running compiled step plans and dispatching telemetry.
    """
    @abstractmethod
    def run(self, plan: dict) -> dict:
        """
        Executes a plan block of task steps sequentially.
        """
        pass

class SequentialExecutionEngine(ExecutionEngine):
    """
    Core executor that manages plan state transitions.
    """
    def __init__(self, event_bus: EventBus):
        self._bus = event_bus

    def run(self, plan: dict) -> dict:
        logger.info(f"Received plan execution request: {plan.get('id', 'unassigned-plan')}")
        
        # 1. Validate
        if not plan.get("steps"):
            error_msg = "Plan contains no steps."
            logger.error(f"Validation failed: {error_msg}")
            self._bus.publish(EventType.ERROR_OCCURRED, {"error": error_msg})
            return {"status": "failed", "error": error_msg}
            
        logger.info("Plan validation successful.")
        self._bus.publish(EventType.PLAN_CREATED, plan)

        # 2. Run Step loop
        steps = plan["steps"]
        results = []
        for i, step in enumerate(steps):
            step_id = step.get("id", f"step-{i}")
            tool_name = step.get("tool", "unknown-tool")
            logger.info(f"Executing step {i+1}/{len(steps)}: {step.get('name', 'unnamed')}")
            
            # Dispatch selection/start events
            self._bus.publish(EventType.TOOL_SELECTED, {"step_id": step_id, "tool": tool_name})
            self._bus.publish(EventType.TOOL_STARTED, {"step_id": step_id, "tool": tool_name})
            
            # Execute step simulation
            step_result = {
                "step_id": step_id,
                "status": "success",
                "output": f"Mock executed tool {tool_name}"
            }
            results.append(step_result)
            
            # Dispatch finish event
            self._bus.publish(EventType.TOOL_FINISHED, {"step_id": step_id, "result": step_result})
            
        # 3. Finish
        logger.info(f"Sequential plan execution finished. Steps executed: {len(steps)}")
        return {"status": "completed", "results": results}
