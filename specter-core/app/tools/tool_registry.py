from typing import Dict, List, Optional
from app.tools.tool import Tool
from app.tools.schemas import ToolState
from app.tools.exceptions import ToolException, ToolNotFoundException

class ToolRegistry:
    """Stores tools and performs capability resolution."""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        # Maps capabilities -> tool name
        self._capability_map: Dict[str, str] = {}

    def register(self, tool: Tool) -> None:
        """Registers a tool instance and binds its capabilities."""
        name = tool.descriptor().name
        if name in self._tools:
            raise ToolException(f"Tool registration conflict: Name '{name}' already registered.")
            
        self._tools[name] = tool
        tool.transition_to(ToolState.READY)
        
        # Map capabilities
        for cap in tool.descriptor().capabilities:
            self._capability_map[cap] = name

    def unregister(self, name: str) -> None:
        """Removes a tool from registration and maps."""
        if name in self._tools:
            tool = self._tools.pop(name)
            tool.transition_to(ToolState.UNLOADED)
            # Remove from capability maps
            caps_to_remove = [k for k, v in self._capability_map.items() if v == name]
            for cap in caps_to_remove:
                self._capability_map.pop(cap, None)

    def get_tool(self, name: str) -> Optional[Tool]:
        """Retrieves registered tool by name."""
        return self._tools.get(name)

    def resolve_by_capability(self, capability: str) -> Tool:
        """Resolves a registered tool that implements the requested capability."""
        tool_name = self._capability_map.get(capability)
        if not tool_name:
            raise ToolNotFoundException(f"No tool registered satisfying capability: '{capability}'")
        tool = self.get_tool(tool_name)
        if not tool:
            raise ToolNotFoundException(f"Resolved tool '{tool_name}' but it was not found in registry.")
        return tool

    def list_tools(self) -> List[Tool]:
        """Returns all registered tool instances."""
        return list(self._tools.values())
