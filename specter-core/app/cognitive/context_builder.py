from typing import Any, Dict
from app.cognitive.schemas import Context
from app.cognitive.exceptions import CognitiveException

class ContextBuilder:
    """Compiles local agent state into a structured Context schema."""

    def __init__(self):
        # The 8 mandatory allowed keys
        self.allowed_keys = {
            "goal", "task", "memory", "conversation", 
            "events", "plugins", "tools", "environment"
        }

    def build(self, raw_context_data: Dict[str, Any]) -> Context:
        """
        Validate and compile context dictionary.
        Raises CognitiveException if any unrecognized key is provided.
        """
        provided_keys = set(raw_context_data.keys())
        extra_keys = provided_keys - self.allowed_keys
        missing_keys = self.allowed_keys - provided_keys

        if extra_keys:
            raise CognitiveException(
                f"Validation error: Context builder collected unauthorized keys: {extra_keys}. "
                f"Only the following 8 areas are allowed: {self.allowed_keys}"
            )

        # If any of the mandatory keys are missing, we default them to empty dictionaries to satisfy Schema
        sanitized_data = {}
        for key in self.allowed_keys:
            val = raw_context_data.get(key)
            if val is None:
                sanitized_data[key] = {}
            else:
                if isinstance(val, dict):
                    sanitized_data[key] = val
                else:
                    # Convert objects to standard dictionary representation
                    sanitized_data[key] = {"data": str(val)}

        return Context(
            goal=sanitized_data["goal"],
            task=sanitized_data["task"],
            memory=sanitized_data["memory"],
            conversation=sanitized_data["conversation"],
            events=sanitized_data["events"],
            plugins=sanitized_data["plugins"],
            tools=sanitized_data["tools"],
            environment=sanitized_data["environment"]
        )
