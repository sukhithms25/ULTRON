import time
from typing import Optional
from app.executive.executor import BaseExecutor
from app.executive.schemas import ActionRequest, ActionResult
from app.tools.tool_registry import ToolRegistry
from app.tools.schemas import ToolContext, ToolResult, ToolExecutionRecord, ToolState
from app.tools.exceptions import ToolException, ToolNotFoundException, ToolValidationError
from app.telemetry.audit import AuditLogger
from app.telemetry.tracer import Tracer

class ToolExecutor(BaseExecutor):
    """Adapts system Tool executions into the Executive layer flow."""

    def __init__(
        self,
        registry: ToolRegistry,
        audit: Optional[AuditLogger] = None,
        tracer: Optional[Tracer] = None,
    ):
        self.registry = registry
        self.last_record: Optional[ToolExecutionRecord] = None
        self._audit = audit or AuditLogger()
        self._tracer = tracer or Tracer()

    def execute(self, request: ActionRequest) -> ActionResult:
        """Resolves capability, sets up ToolContext, runs, and wraps results."""
        start_time = time.time()
        tool_name_or_cap = request.tool

        # Start a trace span for this tool execution
        trace_id = self._tracer.start_trace(f"tool.execute:{tool_name_or_cap}")
        span = self._tracer.start_span("resolve_and_run", trace_id)
        
        # 1. Resolve Tool (checks capability first, falls back to direct name registry)
        try:
            try:
                tool = self.registry.resolve_by_capability(tool_name_or_cap)
            except ToolNotFoundException:
                # Fallback to direct name lookup
                retrieved = self.registry.get_tool(tool_name_or_cap)
                if not retrieved:
                    raise ToolNotFoundException(f"Could not resolve tool name or capability: '{tool_name_or_cap}'")
                tool = retrieved
        except Exception as e:
            self._audit.record(
                actor="tool_executor",
                action="tool.resolve",
                resource=tool_name_or_cap,
                result="denied",
                reason=str(e),
            )
            self._tracer.finish_span(span)
            self._tracer.finish_trace(trace_id)
            return ActionResult(status="failure", error=str(e))

        self._audit.record(
            actor="tool_executor",
            action="tool.invoked",
            resource=tool.descriptor().name,
            result="pending",
        )

        # 2. Setup ToolContext
        context = ToolContext(
            request_id=request.id,
            execution_policy=request.policy.model_dump(),
            timeout=request.policy.timeout,
            working_directory="E:\\BUILD\\ULTRON",
            runtime_phase="RUNNING"
        )

        # 3. Execution Validation Gating & Run
        record_status = "COMPLETED"
        error_msg = None
        ret_val = None

        try:
            # Stage 1 Validation: Parameter types check
            # Validation happens while tool is still READY. If it fails, tool stays READY.
            tool.validate_parameters(request.parameters)
            
            # Transition tool to EXECUTING
            tool.transition_to(ToolState.EXECUTING)
            
            # Execute tool synchronously
            tool_res = tool.execute(context, request.parameters)
            
            if tool_res.status == "failure":
                tool.transition_to(ToolState.FAILED)
                record_status = "FAILED"
                error_msg = tool_res.error
            else:
                tool.transition_to(ToolState.COMPLETED)
                
            ret_val = ActionResult(
                status=tool_res.status,
                data=tool_res.data,
                error=tool_res.error
            )
            
            # Reset tool back to READY for next execution
            tool.transition_to(ToolState.READY)

        except ToolValidationError as err:
            # Parameter validation failed before execution started; tool remains READY
            record_status = "FAILED"
            error_msg = f"Parameter validation failed: {err}"
            self._audit.record(
                actor="tool_executor",
                action="tool.validation_failed",
                resource=tool.descriptor().name,
                result="failure",
                reason=error_msg,
            )
            ret_val = ActionResult(status="failure", error=error_msg)
        except Exception as err:
            # Runtime crash during execution
            if tool.state() == ToolState.EXECUTING:
                tool.transition_to(ToolState.FAILED)
            record_status = "FAILED"
            error_msg = f"Runtime crash: {err}"
            self._audit.record(
                actor="tool_executor",
                action="tool.execution_failed",
                resource=tool.descriptor().name,
                result="failure",
                reason=error_msg,
            )
            ret_val = ActionResult(status="failure", error=error_msg)
            # Reset to READY if failed
            if tool.state() == ToolState.FAILED:
                tool.transition_to(ToolState.READY)
            
        end_time = time.time()
        duration = end_time - start_time
        
        # Audit: execution completed
        self._audit.record(
            actor="tool_executor",
            action="tool.execution_completed",
            resource=tool.descriptor().name,
            result=record_status,
            duration_ms=round(duration * 1000, 3),
        )

        # Close trace
        self._tracer.finish_span(span)
        self._tracer.finish_trace(trace_id)

        # Compile execution record
        self.last_record = ToolExecutionRecord(
            tool_id=tool.descriptor().name,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            status=record_status,
            retries=0,
            validation_result=(record_status == "COMPLETED"),
            error=error_msg
        )

        return ret_val
