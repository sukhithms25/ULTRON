from typing import Dict, Any, Optional
from app.executive.schemas import ActionResult

class ResultValidator:
    """Performs Technical and Semantic validations on tool execution results."""

    def validate(self, result: ActionResult, expectation: Optional[Dict[str, Any]] = None) -> bool:
        """Runs validation checks."""
        # 1. Technical Validation (exit codes, status error fields)
        if result.status == "failure" or result.error:
            result.validation_valid = False
            return False

        # 2. Semantic Validation (checks if intent matches outcome)
        if expectation:
            for key, expected_value in expectation.items():
                actual_value = result.data.get(key)
                if actual_value != expected_value:
                    result.validation_valid = False
                    return False

        result.validation_valid = True
        return True
