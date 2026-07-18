from abc import ABC, abstractmethod
from typing import Dict, Any

class PipelineStage(ABC):
    """
    Contract interface representing a single swappable command processing stage.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes stage logic on the context dictionary and passes updated state forward.
        """
        pass
