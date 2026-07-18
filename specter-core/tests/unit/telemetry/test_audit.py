import pytest
from app.telemetry.audit import AuditLogger
from app.telemetry.exceptions import AuditException


def test_successful_audit_record():
    audit = AuditLogger()
    record = audit.record(
        actor="agent-1",
        action="terminal.execute",
        resource="bash",
        result="success",
        reason="permitted by policy",
    )
    assert record.actor == "agent-1"
    assert record.action == "terminal.execute"
    assert record.resource == "bash"
    assert record.result == "success"
    assert record.reason == "permitted by policy"


def test_failed_audit_record():
    audit = AuditLogger()
    record = audit.record(
        actor="agent-2",
        action="terminal.execute",
        resource="rm -rf /",
        result="denied",
        reason="destructive command blocked",
    )
    assert record.result == "denied"
    assert record.reason == "destructive command blocked"


def test_audit_record_has_timestamp():
    audit = AuditLogger()
    record = audit.record(actor="a", action="b", resource="c", result="ok")
    assert record.timestamp > 0


def test_audit_record_stores_metadata():
    audit = AuditLogger()
    record = audit.record(
        actor="a", action="b", resource="c", result="ok",
        extra_field="some_val"
    )
    assert record.metadata.get("extra_field") == "some_val"


def test_filter_by_actor():
    audit = AuditLogger()
    audit.record(actor="alice", action="read", resource="file.txt", result="success")
    audit.record(actor="bob", action="write", resource="file.txt", result="success")
    audit.record(actor="alice", action="delete", resource="file.txt", result="denied")
    results = audit.filter_by_actor("alice")
    assert len(results) == 2
    assert all(r.actor == "alice" for r in results)


def test_filter_by_action():
    audit = AuditLogger()
    audit.record(actor="a", action="read", resource="x", result="ok")
    audit.record(actor="b", action="write", resource="y", result="ok")
    results = audit.filter_by_action("read")
    assert len(results) == 1


def test_filter_by_result():
    audit = AuditLogger()
    audit.record(actor="a", action="x", resource="r", result="denied")
    audit.record(actor="b", action="y", resource="s", result="success")
    denied = audit.filter_by_result("denied")
    assert len(denied) == 1


def test_records_are_immutable_copies():
    audit = AuditLogger()
    audit.record(actor="a", action="b", resource="c", result="ok")
    first_copy = audit.records()
    second_copy = audit.records()
    assert first_copy is not second_copy


def test_empty_actor_raises():
    audit = AuditLogger()
    with pytest.raises(AuditException):
        audit.record(actor="", action="b", resource="c", result="ok")


def test_empty_action_raises():
    audit = AuditLogger()
    with pytest.raises(AuditException):
        audit.record(actor="a", action="", resource="c", result="ok")


def test_clear_removes_all_records():
    audit = AuditLogger()
    audit.record(actor="a", action="b", resource="c", result="ok")
    audit.clear()
    assert len(audit.records()) == 0
