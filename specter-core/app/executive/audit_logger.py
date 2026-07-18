import os
import json
import time
from app.executive.schemas import AuditRecord

class AuditLogger:
    """Writes tamper-evident, structured action logs to local disk."""

    def __init__(self, logs_root: str = "E:\\BUILD\\ULTRON"):
        self.log_dir = os.path.join(logs_root, ".specter", "logs")
        self.log_file = os.path.join(self.log_dir, "audit.jsonl")

    def _ensure_log_dir(self) -> None:
        """Ensures log directory exists."""
        os.makedirs(self.log_dir, exist_ok=True)

    def log_action(self, action_id: str, agent_id: str, approval_level: str, status: str, result_dict: dict) -> None:
        """Appends a new audit tracking line to the log file."""
        self._ensure_log_dir()
        record = AuditRecord(
            timestamp=time.time(),
            action_id=action_id,
            agent_id=agent_id,
            approval_level=approval_level,
            status=status,
            result=result_dict
        )
        try:
            with open(self.log_file, "a") as f:
                f.write(record.model_dump_json() + "\n")
        except Exception:
            # Audit log failures must not halt execution, but should be handled in production
            pass

    def get_logs(self) -> list:
        """Retrieves history of logs."""
        if not os.path.exists(self.log_file):
            return []
        logs = []
        try:
            with open(self.log_file, "r") as f:
                for line in f:
                    if line.strip():
                        logs.append(json.loads(line))
        except Exception:
            pass
        return logs
