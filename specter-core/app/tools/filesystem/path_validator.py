import os
from pathlib import Path
from typing import Optional

from app.tools.filesystem.exceptions import (
    PathTraversalException,
    WorkspaceViolationException,
    PathNotFoundException,
    SymlinkException,
    ForbiddenOperationException,
)

# Forbidden operation verbs — any call containing these must never be permitted.
FORBIDDEN_OPERATIONS = frozenset([
    "write", "delete", "remove", "rename", "copy", "move",
    "create", "mkdir", "chmod", "chown", "truncate", "unlink",
])


class PathValidator:
    """
    Enforces the read-only filesystem sandbox.

    Every path accessed by the FilesystemTool MUST pass through this
    validator before disk I/O is performed. Raises security exceptions
    on any violation.
    """

    def __init__(self, workspace_root: str, allow_symlinks: bool = False):
        self._root = Path(workspace_root).resolve()
        self._allow_symlinks = allow_symlinks

    @property
    def workspace_root(self) -> Path:
        return self._root

    # ── Core validation ────────────────────────────────────────────────────────

    def validate(self, raw_path: str) -> Path:
        """
        Validates and normalizes a path string.

        Steps:
          1. Detect literal ``..`` traversal components.
          2. Resolve the absolute path relative to workspace root.
          3. Confirm the resolved path is inside the workspace root.
          4. For symlinks, resolve and re-validate the final target.
          5. Confirm existence on disk.

        Returns the resolved, safe ``Path`` object.
        """
        # 1. Traversal detection before any resolution
        raw = Path(raw_path)
        for part in raw.parts:
            if part == "..":
                raise PathTraversalException(
                    f"Path traversal detected in: '{raw_path}'"
                )

        # 2. Build absolute path
        if raw.is_absolute():
            candidate = raw
        else:
            candidate = self._root / raw

        # 3. Resolve without following symlinks first
        try:
            resolved = candidate.resolve()
        except OSError as exc:
            raise PathNotFoundException(f"Cannot resolve path '{raw_path}': {exc}")

        # 4. Workspace boundary check
        try:
            resolved.relative_to(self._root)
        except ValueError:
            raise WorkspaceViolationException(
                f"Path '{raw_path}' resolves to '{resolved}', which is outside "
                f"the workspace root '{self._root}'."
            )

        # 5. Symlink safety
        if resolved.is_symlink():
            if not self._allow_symlinks:
                raise SymlinkException(
                    f"Symlink at '{resolved}' is not permitted in read-only mode."
                )
            # If symlinks are allowed, re-validate the final target
            link_target = resolved.resolve()
            try:
                link_target.relative_to(self._root)
            except ValueError:
                raise SymlinkException(
                    f"Symlink '{resolved}' resolves to '{link_target}', "
                    f"which escapes the workspace root."
                )

        # 6. Existence check
        if not resolved.exists():
            raise PathNotFoundException(f"Path does not exist: '{resolved}'")

        return resolved

    def validate_exists(self, raw_path: str) -> Path:
        """Alias for validate() — makes call sites more readable."""
        return self.validate(raw_path)

    def is_within_workspace(self, path: Path) -> bool:
        """Returns True if path is inside workspace root without raising."""
        try:
            path.relative_to(self._root)
            return True
        except ValueError:
            return False

    def normalize(self, raw_path: str) -> str:
        """Returns a POSIX-style normalized string without full validation."""
        raw = Path(raw_path)
        if not raw.is_absolute():
            raw = self._root / raw
        return raw.as_posix()
