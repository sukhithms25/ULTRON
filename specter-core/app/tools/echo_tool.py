import time
from app.tools.tool import Tool
from app.tools.schemas import ToolDescriptor, ToolContext, ToolResult, ToolState

class EchoTool(Tool):
    """Concrete mock tool that echoes input parameters back."""

    def __init__(self):
        desc = ToolDescriptor(
            name="EchoTool",
            version="1.0.0",
            author="Specter Team",
            tags=["utility", "test"],
            capabilities=["utility.echo"],
            permissions=[],
            experimental=False,
            idempotent=True,
            parameter_schemas={
                "message": {"type": str, "required": True},
                "count": {"type": int, "required": False}
            }
        )
        super().__init__(desc)

    def execute(self, context: ToolContext, parameters: dict) -> ToolResult:
        # Echo back
        start_time = time.perf_counter()
        self.validate_parameters(parameters)
        
        msg = parameters.get("message", "")
        count = parameters.get("count", 1)
        
        echoed = msg * count
        
        duration = time.perf_counter() - start_time
        
        return ToolResult(
            status="success",
            data={"echo": echoed},
            execution_time=duration
        )
