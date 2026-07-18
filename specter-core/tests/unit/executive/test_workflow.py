import pytest
from app.executive.workflow_engine import WorkflowEngine
from app.executive.rollback_engine import RollbackEngine
from app.executive.schemas import ActionRequest, ActionState
from app.executive.exceptions import RollbackFailedException

def test_workflow_engine():
    engine = WorkflowEngine()
    req1 = ActionRequest(id="act-1", tool="FileTool")
    req2 = ActionRequest(id="act-2", tool="TerminalTool")
    
    state = engine.start_workflow("flow-101", [req1, req2])
    assert state.task_status["act-1"] == "pending"
    
    engine.update_step_status("flow-101", "act-1", "completed")
    assert state.task_status["act-1"] == "completed"
    assert "act-1" in state.executed_steps

def test_rollback_engine_lifo():
    engine = RollbackEngine()
    tracker = []

    engine.register_rollback("act-1", lambda: tracker.append("rollback-1"))
    engine.register_rollback("act-2", lambda: tracker.append("rollback-2"))
    
    engine.execute_rollback()
    
    # Assert LIFO execution order (act-2 rolled back first)
    assert tracker == ["rollback-2", "rollback-1"]
    assert len(engine.rollback_stack) == 0

def test_rollback_engine_failure():
    engine = RollbackEngine()
    
    def bad_rollback():
        raise RuntimeError("Crash")
        
    engine.register_rollback("act-1", bad_rollback)
    with pytest.raises(RollbackFailedException):
        engine.execute_rollback()
