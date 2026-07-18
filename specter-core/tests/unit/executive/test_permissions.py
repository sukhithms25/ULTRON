import pytest
from app.executive.permission_engine import PermissionEngine
from app.executive.schemas import ActionRequest, ApprovalLevel
from app.executive.exceptions import PermissionDeniedException

@pytest.fixture
def permission_engine():
    return PermissionEngine(workspace_root="E:\\BUILD\\ULTRON")

def test_permission_path_bounds(permission_engine):
    # Path inside workspace
    req_ok = ActionRequest(
        id="act-1",
        tool="FileTool",
        parameters={"path": "E:\\BUILD\\ULTRON\\specter-core\\app\\main.py", "action": "write"}
    )
    level = permission_engine.check_permission(req_ok)
    assert level == ApprovalLevel.USER_CONFIRM

    # Path outside workspace root triggers DENY/PermissionDeniedException
    req_outside = ActionRequest(
        id="act-2",
        tool="FileTool",
        parameters={"path": "C:\\Windows\\System32\\cmd.exe", "action": "read"}
    )
    with pytest.raises(PermissionDeniedException):
        permission_engine.check_permission(req_outside)

def test_permission_commands(permission_engine):
    # Simple terminal command requires USER_CONFIRM
    req_cli = ActionRequest(
        id="act-3",
        tool="TerminalTool",
        parameters={"command": "git status"}
    )
    assert permission_engine.check_permission(req_cli) == ApprovalLevel.USER_CONFIRM

    # RISKY commands block using pipe or chaining
    req_risky = ActionRequest(
        id="act-4",
        tool="TerminalTool",
        parameters={"command": "git status && rm -rf /"}
    )
    assert permission_engine.check_permission(req_risky) == ApprovalLevel.DENY

    # Destructive commands trigger ADMIN_CONFIRM
    req_destructive = ActionRequest(
        id="act-5",
        tool="TerminalTool",
        parameters={"command": "rm file.txt"}
    )
    assert permission_engine.check_permission(req_destructive) == ApprovalLevel.ADMIN_CONFIRM
