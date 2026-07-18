from app.config import settings
from app.events import EventBus, InMemoryEventBus, EventType
from app.execution import ExecutionEngine, SequentialExecutionEngine
from app.tools import ToolRegistry
from app.memory import MemoryProvider
from app.permissions import PermissionManager
from app.context import ContextProvider
from app.utils.logging import get_logger

logger = get_logger("app.core.kernel")

class SpecterKernel:
    """
    Main Orchestrator coordinating core workflow planning, permissions, context, and tool executions.
    """
    def __init__(
        self,
        event_bus: EventBus = None,
        execution_engine: ExecutionEngine = None,
        tool_registry: ToolRegistry = None,
        memory_provider: MemoryProvider = None,
        permission_manager: PermissionManager = None,
        context_provider: ContextProvider = None
    ):
        logger.info("Initializing Specter AI Core Kernel...")
        self.config = settings
        
        # Inject dependency modules, fallback to standard stubs
        self.event_bus = event_bus or InMemoryEventBus()
        self.execution_engine = execution_engine or SequentialExecutionEngine(self.event_bus)
        self.tool_registry = tool_registry or ToolRegistry()
        
        # Contracts (unimplemented or mock injected)
        self.memory = memory_provider
        self.permissions = permission_manager
        self.context = context_provider

        logger.info("Specter AI Core Kernel initialization complete.")

    def run_command(self, cmd: str) -> dict:
        logger.info(f"Kernel routing user command: '{cmd}'")
        self.event_bus.publish(EventType.USER_COMMAND_RECEIVED, {"command": cmd})
        
        # Simulate creating a plan
        mock_plan = {
            "id": "plan-001",
            "prompt": cmd,
            "steps": [
                {"id": "step-1", "name": "Scan workspace directories", "tool": "FileTool"},
                {"id": "step-2", "name": "Compile code", "tool": "TerminalTool"}
            ]
        }
        
        # Execute plan steps sequentially
        result = self.execution_engine.run(mock_plan)
        return result
