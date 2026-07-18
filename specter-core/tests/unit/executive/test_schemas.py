import pytest
from app.executive.schemas import (
    ActionState, ApprovalLevel, ExecutionPolicy, ActionRequest, 
    ActionResult, ApprovalRequest, PermissionScope, AuditRecord, WorkflowState
)

def test_execution_policy():
    policy = ExecutionPolicy(
        requires_approval=True,
        allow_parallel=False,
        timeout=30,
        max_retries=2,
        rollback_strategy="compensate",
        audit_level="verbose",
        validation_required=True
    )
    assert policy.timeout == 30
    assert policy.rollback_strategy == "compensate"

def test_action_request():
    req = ActionRequest(
        id="act-1",
        tool="TerminalTool",
        parameters={"command": "ls"},
        required_permissions=["execute"],
        policy=ExecutionPolicy(requires_approval=True),
        state=ActionState.CREATED
    )
    assert req.state == ActionState.CREATED
    assert req.tool == "TerminalTool"
    assert req.policy.requires_approval is True
