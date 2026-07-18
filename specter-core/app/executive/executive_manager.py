from typing import Dict, Any, List, Optional, Callable
from app.executive.schemas import ActionRequest, ActionState, ActionResult, ApprovalLevel, ExecutionPolicy
from app.executive.exceptions import ExecutiveException, ExecutionFailedException
from app.executive.permission_engine import PermissionEngine
from app.executive.approval_engine import ApprovalEngine
from app.executive.tool_scheduler import ToolScheduler
from app.executive.executor import BaseExecutor, MockExecutor
from app.executive.result_validator import ResultValidator
from app.executive.rollback_engine import RollbackEngine
from app.executive.audit_logger import AuditLogger
from app.telemetry.tracer import Tracer

class ExecutiveManager:
    """Orchestrates the entire Executive lifecycle flow."""

    def __init__(
        self,
        permission_engine: PermissionEngine,
        approval_engine: ApprovalEngine,
        tool_scheduler: ToolScheduler,
        executor: BaseExecutor = None,
        result_validator: ResultValidator = None,
        rollback_engine: RollbackEngine = None,
        audit_logger: AuditLogger = None,
        tracer: Tracer = None
    ):
        self.permissions = permission_engine
        self.approval = approval_engine
        self.scheduler = tool_scheduler
        self.executor = executor or MockExecutor()
        self.validator = result_validator or ResultValidator()
        self.rollback = rollback_engine or RollbackEngine()
        self.audit = audit_logger or AuditLogger()
        self._tracer = tracer or Tracer()

    def execute_action(
        self,
        request: ActionRequest,
        agent_id: str,
        expectation: Optional[Dict[str, Any]] = None,
        compensation_func: Optional[Callable[[], Any]] = None
    ) -> ActionResult:
        """
        Executes a single action through the safety, scheduling, 
        validation, and audit phases.
        """
        # 0. Open trace for this goal
        trace_id = self._tracer.start_trace(f"executive.action:{request.id}")
        exec_span = self._tracer.start_span("goal_received", trace_id)
        exec_span.set_metadata("action_id", request.id)
        exec_span.set_metadata("tool", request.tool)

        # 1. Created and Enqueued
        request.state = ActionState.CREATED
        self.scheduler.enqueue(request)
        
        # 2. Scheduled
        self.scheduler.schedule_next()

        run_span = self._tracer.start_span("execution_started", trace_id)
        
        approval_level = ApprovalLevel.AUTO
        try:
            # 3. Permission Check
            request.state = ActionState.WAITING_PERMISSION
            approval_level = self.permissions.check_permission(request)

            # 4. Approval Engine Validation
            request.state = ActionState.WAITING_APPROVAL
            self.approval.request_approval(request, approval_level)

            # 5. Execution Run
            request.state = ActionState.RUNNING
            result = self.executor.execute(request)

            # 6. Result Validation Check
            request.state = ActionState.VALIDATING
            is_valid = self.validator.validate(result, expectation)

            if not is_valid:
                raise ExecutionFailedException(result.error or "Semantic validation checks failed.")

            # Success path
            request.state = ActionState.COMPLETED
            self.scheduler.complete_action(request.id, success=True)
            
            # Register rollback compensation if requested
            if request.policy.rollback_strategy == "compensate" and compensation_func:
                self.rollback.register_rollback(request.id, compensation_func)

            self.audit.log_action(
                action_id=request.id,
                agent_id=agent_id,
                approval_level=approval_level.value,
                status=request.state.value,
                result_dict=result.model_dump()
            )
            self._tracer.finish_span(run_span)
            self._tracer.finish_span(exec_span)
            self._tracer.finish_trace(trace_id)
            return result

        except Exception as e:
            # Failure path
            request.state = ActionState.FAILED
            self.scheduler.complete_action(request.id, success=False)
            
            # Trigger Rollback stack if configured
            if request.policy.rollback_strategy == "compensate":
                try:
                    self.rollback.execute_rollback()
                    request.state = ActionState.ROLLED_BACK
                except Exception as rollback_err:
                    request.state = ActionState.FAILED
                    # log audit with failed rollback
                    self.audit.log_action(
                        action_id=request.id,
                        agent_id=agent_id,
                        approval_level=approval_level.value,
                        status=ActionState.FAILED.value,
                        result_dict={"error": f"Execution failed: {e}. Rollback crashed: {rollback_err}"}
                    )
                    raise
                    
            self.audit.log_action(
                action_id=request.id,
                agent_id=agent_id,
                approval_level=approval_level.value,
                status=request.state.value,
                result_dict={"error": str(e)}
            )
            self._tracer.finish_span(run_span)
            self._tracer.finish_span(exec_span)
            self._tracer.finish_trace(trace_id)
            
            if isinstance(e, ExecutiveException):
                raise
            raise ExecutionFailedException(f"Action execution crashed: {e}")
