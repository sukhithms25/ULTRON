from typing import List, Dict, Any
from .interface import PipelineStage
from app.utils.logging import get_logger

logger = get_logger("app.pipeline.manager")

class CommandPipeline:
    """
    Manager that groups and coordinates execution flows through pipeline stages.
    """
    def __init__(self):
        self._stages: List[PipelineStage] = []

    def add_stage(self, stage: PipelineStage) -> None:
        self._stages.append(stage)
        logger.info(f"Added pipeline stage: '{stage.name}'")

    def execute(self, input_prompt: str) -> Dict[str, Any]:
        context = {"input_prompt": input_prompt}
        logger.info(f"Executing pipeline. Active stages count: {len(self._stages)}")
        for stage in self._stages:
            context = stage.process(context)
        return context
