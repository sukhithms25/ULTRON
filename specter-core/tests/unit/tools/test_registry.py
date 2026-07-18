import pytest
from app.tools.tool_registry import ToolRegistry
from app.tools.echo_tool import EchoTool
from app.tools.schemas import ToolState
from app.tools.exceptions import ToolException, ToolNotFoundException

def test_tool_registry_operations():
    registry = ToolRegistry()
    echo = EchoTool()
    
    assert echo.state() == ToolState.REGISTERED
    
    registry.register(echo)
    assert echo.state() == ToolState.READY
    assert registry.get_tool("EchoTool") == echo
    
    # Capability resolution
    resolved = registry.resolve_by_capability("utility.echo")
    assert resolved == echo
    
    # Conflict duplicate registration checking
    with pytest.raises(ToolException):
        registry.register(echo)
        
    # Unregister lifecycle transition checking
    registry.unregister("EchoTool")
    assert echo.state() == ToolState.UNLOADED
    assert registry.get_tool("EchoTool") is None
    
    # Missing capability check
    with pytest.raises(ToolNotFoundException):
        registry.resolve_by_capability("utility.echo")
