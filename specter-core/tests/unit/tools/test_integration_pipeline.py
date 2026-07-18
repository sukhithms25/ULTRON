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
from app.tools.tool_registry import ToolRegistry
from app.tools.echo_tool import EchoTool
from app.tools.tool_executor import ToolExecutor
from app.executive.schemas import ActionRequest, ExecutionPolicy, ActionState
from app.tools.exceptions import ToolException

@pytest.fixture
def temp_logs_dir():
    path = "E:\\BUILD\\ULTRON\\specter-core\\tests\\unit\\tools\\scratch_logs"
    os.makedirs(path, exist_ok=True)
    yield path
    shutil.rmtree(path, ignore_errors=True)

def test_integration_execution_pipeline(temp_logs_dir):
    # 1. Setup registries
    registry = ToolRegistry()
    echo = EchoTool()
    registry.register(echo)
    
    # 2. Setup Executive engines
    perm = PermissionEngine(workspace_root="E:\\BUILD\\ULTRON")
    appr = ApprovalEngine()
    sched = ToolScheduler()
    executor = ToolExecutor(registry)
    validator = ResultValidator()
    rollback = RollbackEngine()
    audit = AuditLogger(logs_root=temp_logs_dir)
    
    manager = ExecutiveManager(
        permission_engine=perm,
        approval_engine=appr,
        tool_scheduler=sched,
        executor=executor,
        result_validator=validator,
        rollback_engine=rollback,
        audit_logger=audit
    )

    # 3. Create ActionRequest mapping to utility.echo capability
    req = ActionRequest(
        id="act-integrate-1",
        tool="utility.echo",
        parameters={"message": "hello integration", "count": 1},
        policy=ExecutionPolicy(requires_approval=True)
    )
    
    # Run pipeline
    result = manager.execute_action(req, agent_id="agent-integrator")
    
    # 4. Asserts
    assert result.status == "success"
    assert result.data["echo"] == "hello integration"
    assert req.state == ActionState.COMPLETED
    
    # Audit log checks
    logs = audit.get_logs()
    assert len(logs) == 1
    assert logs[0]["action_id"] == "act-integrate-1"
    assert logs[0]["status"] == "COMPLETED"
