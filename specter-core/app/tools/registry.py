from typing import Dict, List
from .interface import Tool
from app.utils.logging import get_logger

logger = get_logger("app.tools.registry")

class ToolRegistry:
    """
    Registry for managing and looking up available workflow tools.
    """
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            logger.warning(f"Overwriting registered tool: {tool.name}")
        self._tools[tool.name] = tool
        logger.info(f"Registered tool: '{tool.name}'")

    def get_tool(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        return self._tools[name]

    def list_tools(self) -> List[Tool]:
        return list(self._tools.values())
