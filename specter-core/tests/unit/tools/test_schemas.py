import pytest
from app.tools.schemas import ToolState, ToolContext, ToolDescriptor, ToolResult, ToolExecutionRecord

def test_tool_descriptor():
    desc = ToolDescriptor(
        name="TestTool",
        capabilities=["test.capability"],
        permissions=["test.permission"],
        parameter_schemas={"param1": {"type": str, "required": True}}
    )
    assert desc.name == "TestTool"
    assert "test.capability" in desc.capabilities
    assert desc.parameter_schemas["param1"]["required"] is True

def test_tool_context():
    context = ToolContext(
        request_id="req-123",
        working_directory="E:\\BUILD\\ULTRON"
    )
    assert context.request_id == "req-123"
    assert context.working_directory == "E:\\BUILD\\ULTRON"
