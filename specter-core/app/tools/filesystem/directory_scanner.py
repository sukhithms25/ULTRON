from pathlib import Path
from typing import List, Optional, Set

from app.tools.filesystem.schemas import DirectoryEntry, DirectoryScan

# Default directories to always exclude
DEFAULT_IGNORE_DIRS: Set[str] = {
    ".git", ".hg", ".svn",
    "node_modules", "__pycache__", ".pytest_cache",
    "venv", ".venv", "env", ".env",
    ".mypy_cache", ".ruff_cache", ".tox",
    "dist", "build", ".eggs",
    ".idea", ".vscode",
}


class DirectoryScanner:
    """
    Lists and recursively scans directories within the workspace.

    Returns structured ``DirectoryScan`` results including file counts
    and total size. Hidden directories (starting with ``.``) and
    configured ignore patterns are excluded by default.
    """

    def __init__(
        self,
        ignore_dirs: Optional[Set[str]] = None,
        skip_hidden: bool = True,
    ):
        self._ignore_dirs = ignore_dirs if ignore_dirs is not None else DEFAULT_IGNORE_DIRS
        self._skip_hidden = skip_hidden

    def _should_skip_dir(self, name: str) -> bool:
        if name in self._ignore_dirs:
            return True
        if self._skip_hidden and name.startswith("."):
            return True
        return False

    def scan(self, root: Path, recursive: bool = False, max_depth: int = 10) -> DirectoryScan:
        """
        Scans a directory and returns a ``DirectoryScan``.

        Args:
            root:      Resolved root directory path.
            recursive: If True, descend into subdirectories.
            max_depth: Maximum recursion depth (default 10).
        """
        result = DirectoryScan(root=str(root))
        self._scan_dir(root, result, recursive=recursive, current_depth=0, max_depth=max_depth)
        return result

    def _scan_dir(
        self,
        directory: Path,
        result: DirectoryScan,
        recursive: bool,
        current_depth: int,
        max_depth: int,
    ) -> None:
        if current_depth > max_depth:
            return

        try:
            entries = sorted(directory.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return

        for item in entries:
            try:
                if item.is_dir():
                    if self._should_skip_dir(item.name):
                        continue
                    child_count = sum(1 for _ in item.iterdir()) if recursive else 0
                    entry = DirectoryEntry(
                        name=item.name,
                        path=str(item),
                        is_directory=True,
                        size_bytes=0,
                        child_count=child_count,
                    )
                    result.entries.append(entry)
                    result.total_directories += 1

                    if recursive and current_depth < max_depth:
                        self._scan_dir(item, result, recursive, current_depth + 1, max_depth)

                elif item.is_file():
                    size = item.stat().st_size
                    entry = DirectoryEntry(
                        name=item.name,
                        path=str(item),
                        is_directory=False,
                        size_bytes=size,
                    )
                    result.entries.append(entry)
                    result.total_files += 1
                    result.total_size_bytes += size

            except (OSError, PermissionError):
                continue

        result.depth = max(result.depth, current_depth)
