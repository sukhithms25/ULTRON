import time
from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional
from app.telemetry.schemas import ProfileResult


class _ProfilerSession:
    """Internal state for a single named profiling session."""

    def __init__(self, operation: str, metadata: Optional[Dict[str, Any]] = None):
        self.operation = operation
        self._metadata = metadata or {}
        self._start: Optional[float] = None
        self._end: Optional[float] = None

    def start(self) -> None:
        self._start = time.time()

    def stop(self) -> ProfileResult:
        if self._start is None:
            raise RuntimeError(f"Profiler session '{self.operation}' was not started.")
        self._end = time.time()
        elapsed_ms = (self._end - self._start) * 1000.0
        return ProfileResult(
            operation=self.operation,
            start_time=self._start,
            end_time=self._end,
            elapsed_ms=elapsed_ms,
            metadata=dict(self._metadata),
        )

    def elapsed(self) -> float:
        """Returns elapsed time in ms from start to now (or stop if already stopped)."""
        if self._start is None:
            return 0.0
        end = self._end if self._end is not None else time.time()
        return (end - self._start) * 1000.0


class Profiler:
    """
    Lightweight wall-clock profiler for the Specter platform.

    Supports:
      start(operation)   — begins a named profiling session
      stop(operation)    — ends the session and records elapsed time
      elapsed(operation) — returns current elapsed ms without stopping
      summary()          — returns all recorded ProfileResult objects
    """

    def __init__(self) -> None:
        self._sessions: Dict[str, _ProfilerSession] = {}
        self._completed: List[ProfileResult] = []

    def start(self, operation: str, **metadata: Any) -> None:
        """Starts (or restarts) a named profiling session."""
        session = _ProfilerSession(operation, dict(metadata))
        session.start()
        self._sessions[operation] = session

    def stop(self, operation: str) -> ProfileResult:
        """Stops the session, records, and returns its ProfileResult."""
        session = self._sessions.get(operation)
        if session is None:
            raise KeyError(f"No active profiler session named '{operation}'.")
        result = session.stop()
        self._completed.append(result)
        del self._sessions[operation]
        return result

    def elapsed(self, operation: str) -> float:
        """Returns elapsed ms for an active session without stopping it."""
        session = self._sessions.get(operation)
        if session is None:
            return 0.0
        return session.elapsed()

    def summary(self) -> List[ProfileResult]:
        """Returns all completed ProfileResult objects."""
        return list(self._completed)

    def clear(self) -> None:
        self._sessions.clear()
        self._completed.clear()

    @contextmanager
    def measure(self, operation: str, **metadata: Any) -> Iterator[None]:
        """Context manager that profiles a block of code."""
        self.start(operation, **metadata)
        try:
            yield
        finally:
            self.stop(operation)
