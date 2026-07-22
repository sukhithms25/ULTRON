import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.tools.tool import Tool
from app.tools.schemas import ToolContext, ToolDescriptor, ToolResult, ToolState

from app.tools.filesystem.path_validator import PathValidator
from app.tools.filesystem.file_reader import FileReader
from app.tools.filesystem.directory_scanner import DirectoryScanner
from app.tools.filesystem.search import FileSearcher
from app.tools.filesystem.metadata import MetadataProvider
from app.tools.filesystem.schemas import FilesystemOperation, TreeNode
from app.tools.filesystem.exceptions import FilesystemException, ForbiddenOperationException

from app.telemetry.logger import Logger
from app.telemetry.metrics import MetricsCollector
from app.telemetry.tracer import Tracer
from app.telemetry.audit import AuditLogger
from app.telemetry.schemas import LogLevel


class FilesystemTool(Tool):
    """
    Read-only filesystem intelligence tool for the Specter platform.

    Capabilities:
      filesystem.read       — Read a text file
      filesystem.list       — List directory contents
      filesystem.search     — Search file contents or names
      filesystem.find       — Find files by glob pattern
      filesystem.metadata   — Get full file metadata (with SHA-256)
      filesystem.tree       — Get recursive directory tree

    Security:
      All write, delete, rename, copy, move, create, chmod, chown
      operations are permanently blocked at this layer.
    """

    def __init__(
        self,
        workspace_root: str,
        max_file_size: int = 5 * 1024 * 1024,
        logger: Optional[Logger] = None,
        metrics: Optional[MetricsCollector] = None,
        tracer: Optional[Tracer] = None,
        audit: Optional[AuditLogger] = None,
    ):
        desc = ToolDescriptor(
            name="FilesystemTool",
            version="1.0.0",
            author="Specter",
            tags=["filesystem", "read-only", "intelligence"],
            capabilities=[
                "filesystem.read",
                "filesystem.list",
                "filesystem.search",
                "filesystem.find",
                "filesystem.metadata",
                "filesystem.tree",
            ],
            permissions=["filesystem.read"],
            experimental=False,
            idempotent=True,
            parameter_schemas={
                "operation": {"type": str, "required": True},
                "path":      {"type": str, "required": False},
                "pattern":   {"type": str, "required": False},
                "query":     {"type": str, "required": False},
                "recursive": {"type": bool, "required": False},
            },
        )
        super().__init__(desc)
        self._workspace_root = workspace_root
        self._validator = PathValidator(workspace_root)
        self._reader = FileReader(max_file_size=max_file_size)
        self._scanner = DirectoryScanner()
        self._searcher = FileSearcher(max_file_size=max_file_size)
        self._meta = MetadataProvider()
        self._log = logger or Logger(subsystem="filesystem", min_level=LogLevel.DEBUG)
        self._metrics = metrics or MetricsCollector()
        self._tracer = tracer or Tracer()
        self._audit = audit or AuditLogger()

    # ── Tool entry point ───────────────────────────────────────────────────────

    def execute(self, context: ToolContext, parameters: dict) -> ToolResult:
        operation = parameters.get("operation", "")
        path_str = parameters.get("path", "")
        actor = context.user_id or context.request_id

        trace_id = self._tracer.start_trace(f"filesystem.{operation}")
        span = self._tracer.start_span(operation, trace_id)
        t0 = time.time()

        self._log.info(
            f"Filesystem operation started: {operation}",
            trace_id=trace_id,
            path=path_str,
        )

        try:
            result = self._dispatch(operation, parameters, actor, trace_id)
            duration_ms = (time.time() - t0) * 1000
            self._metrics.record_timing("filesystem_operation_duration_ms", duration_ms,
                                        tags={"op": operation})
            self._log.info(
                f"Filesystem operation completed: {operation}",
                trace_id=trace_id,
                duration_ms=round(duration_ms, 2),
            )
            self._audit.record(
                actor=actor,
                action=f"filesystem.{operation}",
                resource=path_str or parameters.get("query", parameters.get("pattern", "?")),
                result="success",
            )
            self._tracer.finish_span(span)
            self._tracer.finish_trace(trace_id)
            return result

        except ForbiddenOperationException as exc:
            self._log.error(f"Forbidden filesystem operation: {exc}", trace_id=trace_id)
            self._audit.record(
                actor=actor,
                action=f"filesystem.{operation}",
                resource=path_str,
                result="denied",
                reason=str(exc),
            )
            self._tracer.finish_span(span)
            self._tracer.finish_trace(trace_id)
            return ToolResult(status="failure", error=str(exc))

        except FilesystemException as exc:
            self._log.error(f"Filesystem error [{operation}]: {exc}", trace_id=trace_id)
            self._audit.record(
                actor=actor,
                action=f"filesystem.{operation}",
                resource=path_str,
                result="failure",
                reason=str(exc),
            )
            self._tracer.finish_span(span)
            self._tracer.finish_trace(trace_id)
            return ToolResult(status="failure", error=str(exc))

        except Exception as exc:
            self._log.error(f"Unexpected error [{operation}]: {exc}", trace_id=trace_id)
            self._tracer.finish_span(span)
            self._tracer.finish_trace(trace_id)
            return ToolResult(status="failure", error=f"Internal error: {exc}")

    # ── Dispatcher ─────────────────────────────────────────────────────────────

    def _dispatch(self, operation: str, params: dict, actor: str, trace_id: str) -> ToolResult:
        op = operation.lower()
        if op == FilesystemOperation.READ.value:
            return self._read_file(params, trace_id)
        elif op == FilesystemOperation.LIST.value:
            return self._list_directory(params, trace_id)
        elif op == FilesystemOperation.SEARCH.value:
            return self._search(params, trace_id)
        elif op == FilesystemOperation.FIND.value:
            return self._find_files(params, trace_id)
        elif op == FilesystemOperation.METADATA.value:
            return self._metadata(params, trace_id)
        elif op == FilesystemOperation.TREE.value:
            return self._tree(params, trace_id)
        else:
            # Guard against write operations disguised as unknown operations
            _WRITE_VERBS = {"write", "delete", "remove", "rename", "copy", "move",
                            "create", "mkdir", "chmod", "chown", "truncate", "unlink"}
            if op in _WRITE_VERBS:
                raise ForbiddenOperationException(
                    f"Operation '{operation}' is a write operation and is permanently "
                    f"forbidden by the read-only filesystem policy."
                )
            return ToolResult(status="failure", error=f"Unknown operation: '{operation}'")

    # ── Operations ─────────────────────────────────────────────────────────────

    def _read_file(self, params: dict, trace_id: str) -> ToolResult:
        path_str = params.get("path", "")
        self._metrics.increment("filesystem_reads_total")
        resolved = self._validator.validate(path_str)
        content = self._reader.read(resolved)
        return ToolResult(
            status="success",
            data={
                "path": content.path,
                "content": content.content,
                "size_bytes": content.size_bytes,
                "line_count": content.line_count,
                "encoding": content.encoding,
                "is_truncated": content.is_truncated,
            },
        )

    def _list_directory(self, params: dict, trace_id: str) -> ToolResult:
        path_str = params.get("path", ".")
        recursive = params.get("recursive", False)
        self._metrics.increment("filesystem_directory_scans_total")
        resolved = self._validator.validate(path_str)
        scan = self._scanner.scan(resolved, recursive=recursive)
        entries = [
            {
                "name": e.name,
                "path": e.path,
                "is_directory": e.is_directory,
                "size_bytes": e.size_bytes,
            }
            for e in scan.entries
        ]
        return ToolResult(
            status="success",
            data={
                "root": scan.root,
                "entries": entries,
                "total_files": scan.total_files,
                "total_directories": scan.total_directories,
                "total_size_bytes": scan.total_size_bytes,
            },
        )

    def _search(self, params: dict, trace_id: str) -> ToolResult:
        root_str = params.get("path", ".")
        query = params.get("query", "")
        extensions = params.get("extensions", None)
        self._metrics.increment("filesystem_searches_total")
        resolved = self._validator.validate(root_str)
        matches = self._searcher.search_text(resolved, query, extensions=extensions)
        return ToolResult(
            status="success",
            data={
                "query": query,
                "match_count": len(matches),
                "matches": [
                    {
                        "path": m.path,
                        "line_number": m.line_number,
                        "line_content": m.line_content,
                    }
                    for m in matches
                ],
            },
        )

    def _find_files(self, params: dict, trace_id: str) -> ToolResult:
        root_str = params.get("path", ".")
        pattern = params.get("pattern", "*")
        extensions = params.get("extensions", None)
        self._metrics.increment("filesystem_searches_total")
        resolved = self._validator.validate(root_str)
        matches = self._searcher.find_files(resolved, pattern, extensions=extensions)
        return ToolResult(
            status="success",
            data={
                "pattern": pattern,
                "match_count": len(matches),
                "files": [m.path for m in matches],
            },
        )

    def _metadata(self, params: dict, trace_id: str) -> ToolResult:
        path_str = params.get("path", "")
        self._metrics.increment("filesystem_metadata_requests_total")
        resolved = self._validator.validate(path_str)
        meta = self._meta.get(resolved)
        return ToolResult(
            status="success",
            data={
                "name": meta.name,
                "path": meta.path,
                "extension": meta.extension,
                "size_bytes": meta.size_bytes,
                "created_time": meta.created_time,
                "modified_time": meta.modified_time,
                "permissions": meta.permissions,
                "file_type": meta.file_type.value,
                "sha256": meta.sha256,
                "line_count": meta.line_count,
                "is_binary": meta.is_binary,
            },
        )

    def _tree(self, params: dict, trace_id: str) -> ToolResult:
        root_str = params.get("path", ".")
        max_depth = int(params.get("max_depth", 3))
        self._metrics.increment("filesystem_directory_scans_total")
        resolved = self._validator.validate(root_str)
        tree = self._build_tree(resolved, current_depth=0, max_depth=max_depth)

        def _node_to_dict(node: TreeNode) -> dict:
            return {
                "name": node.name,
                "path": node.path,
                "is_directory": node.is_directory,
                "size_bytes": node.size_bytes,
                "children": [_node_to_dict(c) for c in node.children],
            }

        return ToolResult(
            status="success",
            data={"tree": _node_to_dict(tree)},
        )

    def _build_tree(self, path: Path, current_depth: int, max_depth: int) -> TreeNode:
        node = TreeNode(
            name=path.name or str(path),
            path=str(path),
            is_directory=path.is_dir(),
            size_bytes=0 if path.is_dir() else path.stat().st_size,
        )
        if path.is_dir() and current_depth < max_depth:
            from app.tools.filesystem.directory_scanner import DEFAULT_IGNORE_DIRS
            try:
                for child in sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name)):
                    if child.name in DEFAULT_IGNORE_DIRS:
                        continue
                    if child.name.startswith("."):
                        continue
                    if self._validator.is_within_workspace(child):
                        node.children.append(
                            self._build_tree(child, current_depth + 1, max_depth)
                        )
            except PermissionError:
                pass
        return node
