from typing import Dict
from app.cognitive.schemas import ReasoningRequest
from app.cognitive.exceptions import ModelRouteException

class ModelRouter:
    """Routes requests to the correct category of model based on capability requirements."""

    def __init__(self, routes: Dict[str, str] = None):
        # Default routing bindings mapping category to model identifier
        self.routes = routes or {
            "coding": "code-model-llama3-coder",
            "general_reasoning": "reasoning-model-llama3-70b",
            "vision": "vision-model-llava"
        }

    def route(self, category: str) -> str:
        """
        Determines target model string for a given category query.
        Raises ModelRouteException if the category is not registered.
        """
        model = self.routes.get(category.lower())
        if not model:
            raise ModelRouteException(f"No configured model route found for category: '{category}'")
        return model

    def determine_category(self, request: ReasoningRequest) -> str:
        """Assess the ReasoningRequest structure to find the required capability category."""
        # Simple routing heuristic from request metadata or tag choices
        category = request.router_choices.get("category", "general_reasoning")
        return category
