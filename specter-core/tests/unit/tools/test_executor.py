import pytest
from app.tools.tool_executor import ToolExecutor
from app.tools.tool_registry import ToolRegistry
from app.tools.echo_tool import EchoTool
from app.executive.schemas import ActionRequest, ExecutionPolicy
from app.tools.schemas import ToolState, ToolContext

def test_tool_executor_run_ok():
    registry = ToolRegistry()
    echo = EchoTool()
    registry.register(echo)
    
    executor = ToolExecutor(registry)
    
    request = ActionRequest(
        id="act-1",
        tool="utility.echo",
        parameters={"message": "hello", "count": 2},
        policy=ExecutionPolicy(requires_approval=False)
    )
    
    # Assert initial state
    assert echo.state() == ToolState.READY
    
    result = executor.execute(request)
    assert result.status == "success"
    assert result.data["echo"] == "hellohello"
    
    # State transitions check
    assert echo.state() == ToolState.READY  # goes back to ready
    assert executor.last_record is not None
    assert executor.last_record.status == "COMPLETED"

def test_tool_executor_invalid_params():
    registry = ToolRegistry()
    echo = EchoTool()
    registry.register(echo)
    
    executor = ToolExecutor(registry)
    
    # Missing required parameter "message"
    request_missing = ActionRequest(
        id="act-2",
        tool="utility.echo",
        parameters={"count": 3}
    )
    res_missing = executor.execute(request_missing)
    assert res_missing.status == "failure"
    assert "Missing required parameter" in res_missing.error
    assert echo.state() == ToolState.READY # state reset to ready after failure recovery
    
    # Invalid type: "count" is str, expected int
    request_type = ActionRequest(
        id="act-3",
        tool="utility.echo",
        parameters={"message": "ok", "count": "3"}
    )
    res_type = executor.execute(request_type)
    assert res_type.status == "failure"
    assert "Invalid parameter type" in res_type.error

def test_tool_executor_streaming_raises():
    echo = EchoTool()
    context = ToolContext(request_id="req-stream")
    with pytest.raises(NotImplementedError):
        list(echo.stream(context, {"message": "hello"}))
