import time
from typing import Any, Dict, List, Optional, Callable
from app.telemetry.schemas import LogLevel, LogRecord


class Logger:
    """
    Structured logger for the Specter platform.

    Every log record carries: timestamp, level, subsystem, trace_id, message, metadata.
    Handlers are pluggable; by default output is printed to stdout.
    """

    def __init__(
        self,
        subsystem: str,
        min_level: LogLevel = LogLevel.DEBUG,
        handlers: Optional[List[Callable[[LogRecord], None]]] = None,
    ):
        self._subsystem = subsystem
        self._min_level = min_level
        self._handlers: List[Callable[[LogRecord], None]] = handlers or [self._default_handler]
        self._current_trace_id: Optional[str] = None
        self._records: List[LogRecord] = []

    # ── Level ordering ─────────────────────────────────────────────────────────

    _LEVEL_ORDER = {
        LogLevel.DEBUG: 0,
        LogLevel.INFO: 1,
        LogLevel.WARNING: 2,
        LogLevel.ERROR: 3,
        LogLevel.CRITICAL: 4,
    }

    def _is_enabled(self, level: LogLevel) -> bool:
        return self._LEVEL_ORDER[level] >= self._LEVEL_ORDER[self._min_level]

    # ── Handler ────────────────────────────────────────────────────────────────

    @staticmethod
    def _default_handler(record: LogRecord) -> None:
        print(
            f"[{record.level.value}] {record.timestamp:.3f} "
            f"[{record.subsystem}] "
            f"(trace={record.trace_id or '-'}) "
            f"{record.message}"
            + (f" | {record.metadata}" if record.metadata else "")
        )

    def add_handler(self, handler: Callable[[LogRecord], None]) -> None:
        """Registers an additional log handler."""
        self._handlers.append(handler)

    # ── Trace propagation ──────────────────────────────────────────────────────

    def bind_trace(self, trace_id: str) -> None:
        """Binds a trace ID to all subsequent log records from this logger."""
        self._current_trace_id = trace_id

    def unbind_trace(self) -> None:
        self._current_trace_id = None

    # ── Core emit ──────────────────────────────────────────────────────────────

    def _emit(
        self,
        level: LogLevel,
        message: str,
        trace_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> LogRecord:
        if not self._is_enabled(level):
            return None  # type: ignore[return-value]
        record = LogRecord(
            timestamp=time.time(),
            level=level,
            subsystem=self._subsystem,
            message=message,
            trace_id=trace_id or self._current_trace_id,
            metadata=metadata or {},
        )
        self._records.append(record)
        for handler in self._handlers:
            try:
                handler(record)
            except Exception:
                pass
        return record

    # ── Public API ─────────────────────────────────────────────────────────────

    def debug(self, message: str, trace_id: Optional[str] = None, **metadata: Any) -> None:
        self._emit(LogLevel.DEBUG, message, trace_id, metadata)

    def info(self, message: str, trace_id: Optional[str] = None, **metadata: Any) -> None:
        self._emit(LogLevel.INFO, message, trace_id, metadata)

    def warning(self, message: str, trace_id: Optional[str] = None, **metadata: Any) -> None:
        self._emit(LogLevel.WARNING, message, trace_id, metadata)

    def error(self, message: str, trace_id: Optional[str] = None, **metadata: Any) -> None:
        self._emit(LogLevel.ERROR, message, trace_id, metadata)

    def critical(self, message: str, trace_id: Optional[str] = None, **metadata: Any) -> None:
        self._emit(LogLevel.CRITICAL, message, trace_id, metadata)

    # ── Inspection ─────────────────────────────────────────────────────────────

    def records(self) -> List[LogRecord]:
        """Returns all emitted log records (useful for testing)."""
        return list(self._records)

    def clear(self) -> None:
        self._records.clear()
