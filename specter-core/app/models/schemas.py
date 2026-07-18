from pydantic import BaseModel, Field
from typing import List, Dict, Any

class StepModel(BaseModel):
    """
    Pydantic schema representing an individual execution task step.
    """
    id: str
    name: str
    tool: str
    arguments: Dict[str, Any] = Field(default_factory=dict)

class PlanModel(BaseModel):
    """
    Pydantic schema representing a complete sequential workflow plan.
    """
    id: str
    prompt: str
    steps: List[StepModel]
