import time
from contextlib import contextmanager
from typing import Dict, Iterator, List, Optional

from app.kernel.identity import IdentityProvider
from app.telemetry.schemas import SpanRecord, TraceRecord
from app.telemetry.exceptions import TraceException


class Span:
    """A single unit of traced work within a trace tree."""

    def __init__(
        self,
        trace_id: str,
        operation: str,
        parent_span_id: Optional[str] = None,
    ):
        self.trace_id = trace_id
        self.span_id = IdentityProvider.generate_span_id()
        self.parent_span_id = parent_span_id
        self.operation = operation
        self.start_time = time.time()
        self.end_time: Optional[float] = None
        self.duration: Optional[float] = None
        self._metadata: Dict = {}
        self.error: Optional[str] = None

    def set_metadata(self, key: str, value) -> None:
        self._metadata[key] = value

    def set_error(self, error: str) -> None:
        self.error = error

    def finish(self) -> SpanRecord:
        self.end_time = time.time()
        self.duration = (self.end_time - self.start_time) * 1000.0  # ms
        return SpanRecord(
            trace_id=self.trace_id,
            span_id=self.span_id,
            parent_span_id=self.parent_span_id,
            operation=self.operation,
            start_time=self.start_time,
            end_time=self.end_time,
            duration=self.duration,
            metadata=dict(self._metadata),
            error=self.error,
        )


class Tracer:
    """
    Distributed tracer for the Specter platform.

    Supports:
      start_trace()   — begins a new trace context
      start_span()    — opens a child span within the active trace
      finish_span()   — closes the active span, recording its duration
      current_trace() — returns the active trace ID
      current_span()  — returns the active span object
    """

    def __init__(self) -> None:
        self._traces: Dict[str, TraceRecord] = {}
        self._span_records: List[SpanRecord] = []
        self._active_trace_id: Optional[str] = None
        self._span_stack: List[Span] = []

    # ── Trace ──────────────────────────────────────────────────────────────────

    def start_trace(self, operation: str) -> str:
        """Opens a new root-level trace. Returns the new trace_id."""
        trace_id = IdentityProvider.generate_trace_id()
        record = TraceRecord(
            trace_id=trace_id,
            root_operation=operation,
            start_time=time.time(),
        )
        self._traces[trace_id] = record
        self._active_trace_id = trace_id
        self._span_stack.clear()
        return trace_id

    def finish_trace(self, trace_id: Optional[str] = None) -> TraceRecord:
        """Closes the trace and returns its full record."""
        tid = trace_id or self._active_trace_id
        if not tid or tid not in self._traces:
            raise TraceException(f"No active trace found for id '{tid}'")
        record = self._traces[tid]
        record.end_time = time.time()
        if self._active_trace_id == tid:
            self._active_trace_id = None
        return record

    def current_trace(self) -> Optional[str]:
        return self._active_trace_id

    # ── Span ───────────────────────────────────────────────────────────────────

    def start_span(self, operation: str, trace_id: Optional[str] = None) -> Span:
        """Opens a new span under the active trace (or given trace_id)."""
        tid = trace_id or self._active_trace_id
        if not tid:
            raise TraceException("Cannot start a span without an active trace. Call start_trace() first.")
        parent_id = self._span_stack[-1].span_id if self._span_stack else None
        span = Span(trace_id=tid, operation=operation, parent_span_id=parent_id)
        self._span_stack.append(span)
        return span

    def finish_span(self, span: Optional[Span] = None) -> SpanRecord:
        """Closes the given span (or top of stack) and records it."""
        if span is not None:
            # pop this span from stack wherever it is
            target = span
            if target in self._span_stack:
                self._span_stack.remove(target)
        else:
            if not self._span_stack:
                raise TraceException("No active span to finish.")
            target = self._span_stack.pop()

        record = target.finish()
        self._span_records.append(record)
        # Attach span to its trace record
        tid = target.trace_id
        if tid in self._traces:
            self._traces[tid].spans.append(record)
        return record

    def current_span(self) -> Optional[Span]:
        return self._span_stack[-1] if self._span_stack else None

    # ── Context manager ────────────────────────────────────────────────────────

    @contextmanager
    def span(self, operation: str, trace_id: Optional[str] = None) -> Iterator[Span]:
        """Context manager that opens and auto-closes a span."""
        s = self.start_span(operation, trace_id)
        try:
            yield s
        except Exception as exc:
            s.set_error(str(exc))
            raise
        finally:
            self.finish_span(s)

    # ── Inspection ─────────────────────────────────────────────────────────────

    def all_spans(self) -> List[SpanRecord]:
        return list(self._span_records)

    def get_trace(self, trace_id: str) -> Optional[TraceRecord]:
        return self._traces.get(trace_id)
