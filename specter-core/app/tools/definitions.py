from .interface import Tool
from typing import Any
from app.utils.logging import get_logger

logger = get_logger("app.tools.definitions")

class BrowserTool(Tool):
    @property
    def name(self) -> str:
        return "BrowserTool"

    @property
    def description(self) -> str:
        return "Allows automated browser navigation and visual rendering."

    def execute(self, arguments: dict) -> Any:
        logger.info(f"Executing BrowserTool with args: {arguments}")
        return {"status": "mock_success", "msg": "Browser stub response"}

class TerminalTool(Tool):
    @property
    def name(self) -> str:
        return "TerminalTool"

    @property
    def description(self) -> str:
        return "Runs command line processes inside the developer workstation sandboxes."

    def execute(self, arguments: dict) -> Any:
        logger.info(f"Executing TerminalTool with args: {arguments}")
        return {"status": "mock_success", "msg": "Terminal stub response"}

class FileTool(Tool):
    @property
    def name(self) -> str:
        return "FileTool"

    @property
    def description(self) -> str:
        return "Allows file read, write, and directory listings in the workspace."

    def execute(self, arguments: dict) -> Any:
        logger.info(f"Executing FileTool with args: {arguments}")
        return {"status": "mock_success", "msg": "File stub response"}

class GitTool(Tool):
    @property
    def name(self) -> str:
        return "GitTool"

    @property
    def description(self) -> str:
        return "Executes source control operations (diffs, commits, branches)."

    def execute(self, arguments: dict) -> Any:
        logger.info(f"Executing GitTool with args: {arguments}")
        return {"status": "mock_success", "msg": "Git stub response"}

class VSCodeTool(Tool):
    @property
    def name(self) -> str:
        return "VSCodeTool"

    @property
    def description(self) -> str:
        return "Coordinates IDE document management and cursor adjustments."

    def execute(self, arguments: dict) -> Any:
        logger.info(f"Executing VSCodeTool with args: {arguments}")
        return {"status": "mock_success", "msg": "VSCode stub response"}
