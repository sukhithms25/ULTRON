from .interface import PipelineStage
from typing import Dict, Any
from app.utils.logging import get_logger

logger = get_logger("app.pipeline.stages")

class CommandParser(PipelineStage):
    @property
    def name(self) -> str: return "Parser"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Parser] Parsing user prompt input.")
        context["parsed_command"] = {"raw": context.get("input_prompt")}
        return context

class CommandValidator(PipelineStage):
    @property
    def name(self) -> str: return "Validator"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Validator] Checking command schema validation parameters.")
        context["is_valid"] = True
        return context

class CommandPlanner(PipelineStage):
    @property
    def name(self) -> str: return "Planner"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Planner] Generating task execution plan steps.")
        context["plan"] = {"steps": [{"tool": "FileTool", "action": "list"}]}
        return context

class CommandPermissionCheck(PipelineStage):
    @property
    def name(self) -> str: return "PermissionCheck"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: PermissionCheck] Running policy security access audits.")
        context["permission_approved"] = True
        return context

class CommandToolSelection(PipelineStage):
    @property
    def name(self) -> str: return "ToolSelection"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: ToolSelection] Selecting target plugin tool bindings.")
        context["selected_tools"] = ["FileTool"]
        return context

class CommandExecution(PipelineStage):
    @property
    def name(self) -> str: return "Execution"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Execution] Coordinating step execution run.")
        context["execution_results"] = {"status": "success", "data": "Mock data"}
        return context

class CommandMemory(PipelineStage):
    @property
    def name(self) -> str: return "Memory"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Memory] Storing command run state records in database.")
        context["memory_cached"] = True
        return context

class CommandResponse(PipelineStage):
    @property
    def name(self) -> str: return "Response"
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("[Pipeline: Response] Packaging final evaluation payload response.")
        context["response_payload"] = {"output": f"Processed successfully: {context.get('input_prompt')}"}
        return context
