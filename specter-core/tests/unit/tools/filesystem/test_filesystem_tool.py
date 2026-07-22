import pytest
from pathlib import Path
from app.tools.filesystem.filesystem_tool import FilesystemTool
from app.tools.schemas import ToolContext
from app.telemetry.audit import AuditLogger
from app.telemetry.metrics import MetricsCollector
from app.telemetry.tracer import Tracer
from app.telemetry.logger import Logger
from app.telemetry.schemas import LogLevel


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("# MemoryManager lives here\ndef foo():\n    pass\n")
    (tmp_path / "src" / "utils.py").write_text("# utilities\n# TODO: refactor\n")
    (tmp_path / "README.md").write_text("# Specter Project\n")
    (tmp_path / "data.bin").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("git config")
    return tmp_path


@pytest.fixture
def audit():
    return AuditLogger()


@pytest.fixture
def metrics():
    return MetricsCollector()


@pytest.fixture
def tracer():
    return Tracer()


@pytest.fixture
def tool(workspace, audit, metrics, tracer):
    return FilesystemTool(
        workspace_root=str(workspace),
        audit=audit,
        metrics=metrics,
        tracer=tracer,
        logger=Logger(subsystem="fs_test", min_level=LogLevel.DEBUG, handlers=[]),
    )


@pytest.fixture
def context(workspace):
    return ToolContext(
        request_id="req-001",
        user_id="test-user",
        working_directory=str(workspace),
    )


# ── Read file ──────────────────────────────────────────────────────────────────

def test_read_file_success(tool, context, workspace):
    result = tool.execute(context, {"operation": "read_file", "path": "README.md"})
    assert result.status == "success"
    assert "Specter" in result.data["content"]


def test_read_file_binary_rejected(tool, context):
    result = tool.execute(context, {"operation": "read_file", "path": "data.bin"})
    assert result.status == "failure"
    assert "binary" in result.error.lower()


def test_read_file_traversal_blocked(tool, context):
    result = tool.execute(context, {"operation": "read_file", "path": "../secret.txt"})
    assert result.status == "failure"
    assert "traversal" in result.error.lower() or "outside" in result.error.lower() or "path" in result.error.lower()


def test_read_file_missing_path(tool, context):
    result = tool.execute(context, {"operation": "read_file", "path": "nonexistent.txt"})
    assert result.status == "failure"


# ── List directory ─────────────────────────────────────────────────────────────

def test_list_directory(tool, context, workspace):
    result = tool.execute(context, {"operation": "list_directory", "path": "."})
    assert result.status == "success"
    names = {e["name"] for e in result.data["entries"]}
    assert "README.md" in names
    assert "src" in names


def test_list_directory_hidden_excluded(tool, context):
    result = tool.execute(context, {"operation": "list_directory", "path": "."})
    names = {e["name"] for e in result.data["entries"]}
    assert ".git" not in names


def test_list_directory_recursive(tool, context):
    result = tool.execute(context, {"operation": "list_directory", "path": ".", "recursive": True})
    assert result.status == "success"
    names = {e["name"] for e in result.data["entries"]}
    assert "main.py" in names


# ── Search ─────────────────────────────────────────────────────────────────────

def test_search_finds_text(tool, context):
    result = tool.execute(context, {"operation": "search", "path": ".", "query": "TODO"})
    assert result.status == "success"
    assert result.data["match_count"] >= 1


def test_search_finds_classname(tool, context):
    result = tool.execute(context, {"operation": "search", "path": ".", "query": "MemoryManager"})
    assert result.status == "success"
    assert result.data["match_count"] >= 1


# ── Find files ─────────────────────────────────────────────────────────────────

def test_find_python_files(tool, context):
    result = tool.execute(context, {"operation": "find_files", "path": ".", "pattern": "*.py"})
    assert result.status == "success"
    assert result.data["match_count"] >= 2


def test_find_readme(tool, context):
    result = tool.execute(context, {"operation": "find_files", "path": ".", "pattern": "README*"})
    assert result.status == "success"
    assert result.data["match_count"] == 1


# ── Metadata ───────────────────────────────────────────────────────────────────

def test_metadata_sha256(tool, context):
    result = tool.execute(context, {"operation": "metadata", "path": "README.md"})
    assert result.status == "success"
    sha = result.data["sha256"]
    assert sha is not None and len(sha) == 64


def test_metadata_file_type(tool, context):
    result = tool.execute(context, {"operation": "metadata", "path": "README.md"})
    assert result.data["file_type"] == "TEXT"


# ── Tree ───────────────────────────────────────────────────────────────────────

def test_tree_returns_structure(tool, context):
    result = tool.execute(context, {"operation": "tree", "path": ".", "max_depth": 2})
    assert result.status == "success"
    assert "tree" in result.data


# ── Forbidden operations ───────────────────────────────────────────────────────

def test_write_operation_forbidden(tool, context):
    result = tool.execute(context, {"operation": "write", "path": "evil.txt"})
    assert result.status == "failure"
    assert "forbidden" in result.error.lower() or "write" in result.error.lower()


def test_delete_operation_forbidden(tool, context):
    result = tool.execute(context, {"operation": "delete", "path": "README.md"})
    assert result.status == "failure"


# ── Telemetry verification ─────────────────────────────────────────────────────

def test_audit_logged_on_success(tool, context, audit):
    tool.execute(context, {"operation": "read_file", "path": "README.md"})
    records = audit.records()
    assert len(records) >= 1
    assert any(r.result == "success" for r in records)


def test_audit_logged_on_failure(tool, context, audit):
    tool.execute(context, {"operation": "read_file", "path": "does_not_exist.txt"})
    records = audit.records()
    assert any(r.result == "failure" for r in records)


def test_metrics_counter_incremented(tool, context, metrics):
    tool.execute(context, {"operation": "read_file", "path": "README.md"})
    c = metrics.counter("filesystem_reads_total")
    assert c.value >= 1


def test_workspace_restriction_enforced(workspace, audit, metrics, tracer):
    # Create a tool whose workspace is the src subdirectory only
    src = workspace / "src"
    tool = FilesystemTool(
        workspace_root=str(src),
        audit=audit,
        metrics=metrics,
        tracer=tracer,
        logger=Logger(subsystem="restricted", min_level=LogLevel.DEBUG, handlers=[]),
    )
    ctx = ToolContext(request_id="r1", working_directory=str(src))
    # README.md is outside src/
    result = tool.execute(ctx, {"operation": "read_file", "path": str(workspace / "README.md")})
    assert result.status == "failure"
