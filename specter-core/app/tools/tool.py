import time
from abc import ABC, abstractmethod
from typing import Generator
from app.tools.schemas import ToolDescriptor, ToolContext, ToolResult, ToolState
from app.tools.exceptions import ToolValidationError

VALID_TOOL_TRANSITIONS = {
    ToolState.REGISTERED: [ToolState.READY, ToolState.UNLOADED],
    ToolState.READY: [ToolState.EXECUTING, ToolState.UNLOADED],
    ToolState.EXECUTING: [ToolState.COMPLETED, ToolState.FAILED],
    ToolState.COMPLETED: [ToolState.READY, ToolState.UNLOADED],
    ToolState.FAILED: [ToolState.READY, ToolState.UNLOADED],
    ToolState.UNLOADED: []
}

class Tool(ABC):
    """Abstract base class for all Specter system tools."""

    def __init__(self, descriptor: ToolDescriptor):
        self._descriptor = descriptor
        self._state = ToolState.REGISTERED

    def descriptor(self) -> ToolDescriptor:
        """Retrieves tool description and parameters."""
        return self._descriptor

    def state(self) -> ToolState:
        """Returns active lifecycle state."""
        return self._state

    def transition_to(self, next_state: ToolState) -> None:
        """Validates and updates tool lifecycle state."""
        allowed = VALID_TOOL_TRANSITIONS.get(self._state, [])
        if next_state not in allowed:
            raise ToolValidationError(
                f"Invalid tool lifecycle transition: Cannot move '{self._descriptor.name}' from '{self._state.value}' to '{next_state.value}'."
            )
        self._state = next_state

    def validate_parameters(self, parameters: dict) -> None:
        """Validates input parameters against the tool descriptor schema."""
        schemas = self._descriptor.parameter_schemas
        for name, spec in schemas.items():
            required = spec.get("required", False)
            ptype = spec.get("type", str)

            if required and name not in parameters:
                raise ToolValidationError(f"Missing required parameter: '{name}'")
            
            if name in parameters:
                val = parameters[name]
                if not isinstance(val, ptype):
                    raise ToolValidationError(
                        f"Invalid parameter type for '{name}': Expected {ptype.__name__}, got {type(val).__name__}."
                    )

    @abstractmethod
    def execute(self, context: ToolContext, parameters: dict) -> ToolResult:
        """Runs the tool synchronously."""
        pass

    def stream(self, context: ToolContext, parameters: dict) -> Generator[ToolResult, None, None]:
        """Runs the tool asynchronously returning a generator."""
        raise NotImplementedError("Streaming is not supported by this tool.")
