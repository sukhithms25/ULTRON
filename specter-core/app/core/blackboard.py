from typing import Dict, Any, List
from app.utils.logging import get_logger

logger = get_logger("app.core.blackboard")

class Blackboard:
    """
    Central repository for decoupled agent communications and parameters sharing.
    """
    def __init__(self):
        self._entries: Dict[str, Any] = {}
        self._logs: List[str] = []

    def post(self, key: str, value: Any, agent_name: str) -> None:
        self._entries[key] = value
        log_entry = f"Agent '{agent_name}' posted '{key}': {value}"
        self._logs.append(log_entry)
        logger.info(f"[Blackboard] {log_entry}")

    def read(self, key: str) -> Any:
        return self._entries.get(key, None)

    def search_by_prefix(self, prefix: str) -> Dict[str, Any]:
        return {k: v for k, v in self._entries.items() if k.startswith(prefix)}

    def clear(self) -> None:
        self._entries.clear()
        self._logs.clear()
        logger.info("[Blackboard] Blackboard entries cleared.")

    def get_logs(self) -> List[str]:
        return self._logs
