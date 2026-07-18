import pytest
import os
import shutil
from app.executive.executive_manager import ExecutiveManager
from app.executive.permission_engine import PermissionEngine
from app.executive.approval_engine import ApprovalEngine
from app.executive.tool_scheduler import ToolScheduler
from app.executive.result_validator import ResultValidator
from app.executive.rollback_engine import RollbackEngine
from app.executive.audit_logger import AuditLogger
from app.executive.executor import MockExecutor
from app.executive.schemas import ActionRequest, ExecutionPolicy, ActionState
from app.executive.exceptions import ExecutionFailedException

@pytest.fixture
def temp_logs_dir():
    # Setup temporary directory for audit logs
    path = "E:\\BUILD\\ULTRON\\specter-core\\tests\\unit\\executive\\scratch_logs"
    os.makedirs(path, exist_ok=True)
    yield path
    shutil.rmtree(path, ignore_errors=True)

@pytest.fixture
def executive_manager(temp_logs_dir):
    perm = PermissionEngine(workspace_root="E:\\BUILD\\ULTRON")
    appr = ApprovalEngine()
    sched = ToolScheduler()
    executor = MockExecutor()
    validator = ResultValidator()
    rollback = RollbackEngine()
    audit = AuditLogger(logs_root=temp_logs_dir)
    return ExecutiveManager(
        permission_engine=perm,
        approval_engine=appr,
        tool_scheduler=sched,
        executor=executor,
        result_validator=validator,
        rollback_engine=rollback,
        audit_logger=audit
    )

def test_executive_flow_success(executive_manager):
    # Action request with AUTO permission level and successful outcome
    req = ActionRequest(
        id="act-flow-ok",
        tool="FileTool",
        parameters={"path": "E:\\BUILD\\ULTRON\\specter-core\\app\\main.py", "action": "read"},
        policy=ExecutionPolicy(requires_approval=True)
    )
    result = executive_manager.execute_action(req, agent_id="mock-agent")
    assert result.status == "success"
    assert req.state == ActionState.COMPLETED
    
    # Verify audit log recorded it
    logs = executive_manager.audit.get_logs()
    assert len(logs) == 1
    assert logs[0]["action_id"] == "act-flow-ok"
    assert logs[0]["status"] == "COMPLETED"

def test_executive_flow_validation_failure(executive_manager):
    # Action request configured to trigger a mock execution failure
    req = ActionRequest(
        id="act-flow-fail",
        tool="FileTool",
        parameters={"fail_flag": True},
        policy=ExecutionPolicy(requires_approval=True)
    )
    with pytest.raises(ExecutionFailedException):
        executive_manager.execute_action(req, agent_id="mock-agent")
    assert req.state == ActionState.FAILED

    # Check audit log records failure status
    logs = executive_manager.audit.get_logs()
    assert len(logs) == 1
    assert logs[0]["action_id"] == "act-flow-fail"
    assert logs[0]["status"] == "FAILED"

def test_executive_flow_with_rollback(executive_manager):
    # Action request configured with rollback strategy
    req = ActionRequest(
        id="act-flow-rollback",
        tool="FileTool",
        parameters={"fail_flag": True},
        policy=ExecutionPolicy(requires_approval=True, rollback_strategy="compensate")
    )
    
    rollback_tracker = []
    def compensation():
        rollback_tracker.append("compensated")

    # Seed compensation in rollback stack
    executive_manager.rollback.register_rollback("act-flow-rollback", compensation)

    with pytest.raises(ExecutionFailedException):
        executive_manager.execute_action(
            req, 
            agent_id="mock-agent", 
            compensation_func=compensation
        )
    
    # Assert that rollback was executed during the failure flow
    assert req.state == ActionState.ROLLED_BACK
    assert rollback_tracker == ["compensated"]
