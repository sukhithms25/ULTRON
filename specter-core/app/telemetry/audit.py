import time
from typing import Any, Dict, List, Optional
from app.telemetry.schemas import AuditRecord
from app.telemetry.exceptions import AuditException


class AuditLogger:
    """
    Security-sensitive action recorder for the Specter platform.

    Every record captures: timestamp, actor, action, resource, result, reason.

    This is a separate concern from structured logging — audit records are
    immutable, never filtered by log level, and intended for compliance traces.
    """

    def __init__(self) -> None:
        self._records: List[AuditRecord] = []

    def record(
        self,
        actor: str,
        action: str,
        resource: str,
        result: str,
        reason: Optional[str] = None,
        **metadata: Any,
    ) -> AuditRecord:
        """
        Writes an immutable audit record.

        Args:
            actor:    The entity performing the action (agent ID, user, subsystem).
            action:   The action taken (e.g. "terminal.execute", "permission.denied").
            resource: The target resource (e.g. tool name, file path, capability).
            result:   Outcome of the action ("success", "denied", "failure").
            reason:   Optional explanation (e.g. permission rule that matched).
            **metadata: Any additional context to attach.
        """
        if not actor or not action or not resource:
            raise AuditException("AuditLogger.record() requires non-empty actor, action, and resource.")

        record = AuditRecord(
            timestamp=time.time(),
            actor=actor,
            action=action,
            resource=resource,
            result=result,
            reason=reason,
            metadata=dict(metadata),
        )
        self._records.append(record)
        return record

    def records(self) -> List[AuditRecord]:
        """Returns all stored audit records (read-only copy)."""
        return list(self._records)

    def filter_by_actor(self, actor: str) -> List[AuditRecord]:
        return [r for r in self._records if r.actor == actor]

    def filter_by_action(self, action: str) -> List[AuditRecord]:
        return [r for r in self._records if r.action == action]

    def filter_by_result(self, result: str) -> List[AuditRecord]:
        return [r for r in self._records if r.result == result]

    def clear(self) -> None:
        """Clears all audit records. Use only in tests."""
        self._records.clear()
