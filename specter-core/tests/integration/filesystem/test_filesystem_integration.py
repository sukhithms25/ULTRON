"""
Integration test: End-to-end Filesystem Intelligence flow.

Verifies:
  1. Executive receives request
  2. ToolRegistry resolves FilesystemTool via capability
  3. FilesystemTool performs read-only action
  4. Telemetry emitted (metrics + audit)
  5. Audit recorded
  6. Memory updated (ExecutionMemory entry)
  7. Response returned correctly
"""
import time
import uuid
import pytest

from app.tools.filesystem.filesystem_tool import FilesystemTool
from app.tools.tool_registry import ToolRegistry
from app.tools.tool_executor import ToolExecutor
from app.tools.schemas import ToolContext

from app.executive.schemas import ActionRequest, ExecutionPolicy
from app.executive.permission_engine import PermissionEngine
from app.executive.approval_engine import ApprovalEngine
from app.executive.tool_scheduler import ToolScheduler
from app.executive.executive_manager import ExecutiveManager

from app.memory.memory_manager import MemoryManager
from app.memory.schemas import MemoryRecord, MemoryType, MemoryProvenance, MemoryQuery

from app.telemetry.audit import AuditLogger
from app.telemetry.metrics import MetricsCollector
from app.telemetry.tracer import Tracer
from app.telemetry.logger import Logger
from app.telemetry.schemas import LogLevel


@pytest.fixture
def workspace(tmp_path):
    """Creates a minimal project workspace for testing."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text(
        "# Specter main\n# TODO: add CLI\ndef main():\n    pass\n"
    )
    (tmp_path / "src" / "memory_manager.py").write_text(
        "class MemoryManager:\n    pass\n"
    )
    (tmp_path / "README.md").write_text("# Specter\nAI engineering assistant.\n")
    return tmp_path


@pytest.fixture
def telemetry():
    return {
        "audit": AuditLogger(),
        "metrics": MetricsCollector(),
        "tracer": Tracer(),
        "logger": Logger(subsystem="integration_test", min_level=LogLevel.DEBUG, handlers=[]),
    }


@pytest.fixture
def registry(workspace, telemetry):
    reg = ToolRegistry()
    tool = FilesystemTool(
        workspace_root=str(workspace),
        audit=telemetry["audit"],
        metrics=telemetry["metrics"],
        tracer=telemetry["tracer"],
        logger=telemetry["logger"],
    )
    reg.register(tool)
    return reg


@pytest.fixture
def executor(registry, telemetry):
    return ToolExecutor(
        registry=registry,
        audit=telemetry["audit"],
        tracer=telemetry["tracer"],
    )


@pytest.fixture
def executive(executor):
    return ExecutiveManager(
        permission_engine=PermissionEngine(),
        approval_engine=ApprovalEngine(),
        tool_scheduler=ToolScheduler(),
        executor=executor,
    )


@pytest.fixture
def memory():
    return MemoryManager()


def _make_request(capability: str, params: dict) -> ActionRequest:
    return ActionRequest(
        id=str(uuid.uuid4()),
        tool=capability,
        parameters=params,
        policy=ExecutionPolicy(requires_approval=False, validation_required=False),
    )


# ── Test 1: read_file through Executive ───────────────────────────────────────

def test_executive_reads_file_end_to_end(executive, workspace):
    request = _make_request("filesystem.read", {"operation": "read_file", "path": "README.md"})
    result = executive.execute_action(request, agent_id="integration-test")
    assert result.status == "success"
    assert "Specter" in result.data.get("content", "")


# ── Test 2: Tool resolved by capability ───────────────────────────────────────

def test_tool_registry_resolves_capability(registry):
    tool = registry.resolve_by_capability("filesystem.read")
    assert tool is not None
    assert tool.descriptor().name == "FilesystemTool"


# ── Test 3: find_files through Executive ──────────────────────────────────────

def test_executive_finds_python_files(executive):
    request = _make_request("filesystem.find", {"operation": "find_files", "path": ".", "pattern": "*.py"})
    result = executive.execute_action(request, agent_id="integration-test")
    assert result.status == "success"
    assert result.data.get("match_count", 0) >= 2


# ── Test 4: search through Executive ──────────────────────────────────────────

def test_executive_searches_todos(executive):
    request = _make_request("filesystem.search", {"operation": "search", "path": ".", "query": "TODO"})
    result = executive.execute_action(request, agent_id="integration-test")
    assert result.status == "success"
    assert result.data.get("match_count", 0) >= 1


# ── Test 5: Telemetry emitted ─────────────────────────────────────────────────

def test_metrics_emitted_on_read(executive, telemetry):
    request = _make_request("filesystem.read", {"operation": "read_file", "path": "README.md"})
    executive.execute_action(request, agent_id="agent-1")
    reads = telemetry["metrics"].counter("filesystem_reads_total")
    assert reads.value >= 1


# ── Test 6: Audit recorded ────────────────────────────────────────────────────

def test_audit_recorded_on_read(executive, telemetry):
    request = _make_request("filesystem.read", {"operation": "read_file", "path": "README.md"})
    executive.execute_action(request, agent_id="agent-1")
    records = telemetry["audit"].records()
    fs_records = [r for r in records if "filesystem" in r.action]
    assert len(fs_records) >= 1
    assert any(r.result == "success" for r in fs_records)


# ── Test 7: Memory integration ────────────────────────────────────────────────

def test_memory_stores_execution_record(memory, workspace):
    """Verifies that callers can persist filesystem operation results into ExecutionMemory."""
    memory.initialize()

    record = MemoryRecord(
        id=str(uuid.uuid4()),
        timestamp=time.time(),
        source=MemoryProvenance.tool,
        memory_type=MemoryType.EXECUTION,
        importance=0.6,
        payload={
            "tool": "FilesystemTool",
            "operation": "read_file",
            "path": str(workspace / "README.md"),
            "success": True,
        },
        tags=["filesystem", "read"],
    )
    memory.store(record)

    query = MemoryQuery(tags=["filesystem"], memory_types=[MemoryType.EXECUTION])
    results = memory.retrieve(query)
    assert len(results) >= 1
    assert results[0].payload["tool"] == "FilesystemTool"


# ── Test 8: Traversal blocked end-to-end ─────────────────────────────────────

def test_executive_blocks_traversal(executive):
    """
    Traversal paths are blocked at either the PermissionEngine or the
    FilesystemTool layer. Either outcome proves the path was not accessed.
    """
    from app.executive.exceptions import ExecutionFailedException
    from app.executive.exceptions import PermissionDeniedException
    request = _make_request("filesystem.read", {"operation": "read_file", "path": "../../../etc/passwd"})
    try:
        result = executive.execute_action(request, agent_id="attacker")
        # Tool layer returned failure — also correct
        assert result.status == "failure"
    except (ExecutionFailedException, PermissionDeniedException, Exception) as exc:
        # Any exception that mentions access control is correct
        msg = str(exc).lower()
        assert any(kw in msg for kw in ["outside", "denied", "path", "access", "traversal"])




# ── Test 9: Metadata with SHA-256 ────────────────────────────────────────────

def test_executive_gets_metadata_with_sha256(executive):
    request = _make_request("filesystem.metadata", {"operation": "metadata", "path": "README.md"})
    result = executive.execute_action(request, agent_id="agent-1")
    assert result.status == "success"
    sha = result.data.get("sha256")
    assert sha is not None and len(sha) == 64


# ── Test 10: MemoryManager finds class definition ────────────────────────────

def test_finds_class_definition(executive):
    request = _make_request(
        "filesystem.search",
        {"operation": "search", "path": ".", "query": "MemoryManager"}
    )
    result = executive.execute_action(request, agent_id="agent-1")
    assert result.status == "success"
    assert result.data["match_count"] >= 1
