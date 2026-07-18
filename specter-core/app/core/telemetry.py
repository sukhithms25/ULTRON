from typing import Dict, Any, List
import time
from app.utils.logging import get_logger

logger = get_logger("app.core.telemetry")

class Telemetry:
    """
    Records and compiles system performance metrics and task completion rates.
    """
    def __init__(self):
        self.metrics = {
            "execution_time_seconds": 0.0,
            "tasks_completed": 0,
            "failures": 0,
            "retries": 0,
            "tool_usages": {},
            "latency_ms": []
        }
        self._start_time = time.time()

    def record_task_completion(self) -> None:
        self.metrics["tasks_completed"] += 1

    def record_failure(self) -> None:
        self.metrics["failures"] += 1

    def record_retry(self) -> None:
        self.metrics["retries"] += 1

    def record_tool_usage(self, tool_name: str) -> None:
        usages = self.metrics["tool_usages"]
        usages[tool_name] = usages.get(tool_name, 0) + 1

    def record_latency(self, ms: float) -> None:
        self.metrics["latency_ms"].append(ms)

    def finalize_metrics(self) -> Dict[str, Any]:
        self.metrics["execution_time_seconds"] = round(time.time() - self._start_time, 2)
        logger.info(f"Final Telemetry metrics compiled: {self.metrics}")
        return self.metrics
