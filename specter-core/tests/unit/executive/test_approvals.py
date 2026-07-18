import pytest
from app.executive.approval_engine import ApprovalEngine
from app.executive.schemas import ActionRequest, ApprovalLevel
from app.executive.exceptions import ApprovalRejectedException, PermissionDeniedException

def test_approval_engine_auto():
    engine = ApprovalEngine()
    req = ActionRequest(id="act-1", tool="FileTool")
    assert engine.request_approval(req, ApprovalLevel.AUTO) is True

def test_approval_engine_deny():
    engine = ApprovalEngine()
    req = ActionRequest(id="act-2", tool="FileTool")
    with pytest.raises(PermissionDeniedException):
        engine.request_approval(req, ApprovalLevel.DENY)

def test_approval_engine_hook_approve():
    engine = ApprovalEngine()
    req = ActionRequest(id="act-3", tool="TerminalTool")
    
    # Hook that approves
    engine.set_approval_hook(lambda appr: True)
    assert engine.request_approval(req, ApprovalLevel.USER_CONFIRM) is True

def test_approval_engine_hook_reject():
    engine = ApprovalEngine()
    req = ActionRequest(id="act-4", tool="TerminalTool")
    
    # Hook that rejects
    engine.set_approval_hook(lambda appr: False)
    with pytest.raises(ApprovalRejectedException):
        engine.request_approval(req, ApprovalLevel.USER_CONFIRM)
