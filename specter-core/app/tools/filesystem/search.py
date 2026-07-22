import fnmatch
from pathlib import Path
from typing import List, Optional, Set

from app.tools.filesystem.schemas import SearchResult
from app.tools.filesystem.directory_scanner import DEFAULT_IGNORE_DIRS
from app.tools.filesystem.exceptions import SearchException


class FileSearcher:
    """
    Text and filename search engine for the Specter filesystem tool.

    Supports:
      - Filename glob matching (``find_files``)
      - Full-text content search with line numbers
      - Extension filtering
      - Hidden directory and configurable ignore-list exclusion
    """

    def __init__(
        self,
        ignore_dirs: Optional[Set[str]] = None,
        skip_hidden: bool = True,
        max_file_size: int = 5 * 1024 * 1024,
    ):
        self._ignore_dirs = ignore_dirs if ignore_dirs is not None else DEFAULT_IGNORE_DIRS
        self._skip_hidden = skip_hidden
        self._max_file_size = max_file_size

    def _should_skip_dir(self, name: str) -> bool:
        if name in self._ignore_dirs:
            return True
        if self._skip_hidden and name.startswith("."):
            return True
        return False

    def _iter_files(self, root: Path, extensions: Optional[List[str]] = None):
        """Yields all file paths under root respecting ignore rules."""
        try:
            for item in root.rglob("*"):
                # Skip any path component that should be ignored
                skip = False
                for part in item.parts:
                    if self._should_skip_dir(part):
                        skip = True
                        break
                if skip:
                    continue

                if not item.is_file():
                    continue

                if extensions:
                    if item.suffix.lower() not in [e.lower() for e in extensions]:
                        continue

                yield item
        except (OSError, PermissionError):
            return

    # ── Filename glob search ───────────────────────────────────────────────────

    def find_files(
        self,
        root: Path,
        pattern: str,
        extensions: Optional[List[str]] = None,
    ) -> List[SearchResult]:
        """
        Finds files whose names match a glob pattern.

        Args:
            root:       Starting directory.
            pattern:    Glob pattern (e.g. ``*.py``, ``test_*.py``).
            extensions: Optional list of extensions to restrict results.
        """
        results: List[SearchResult] = []
        for path in self._iter_files(root, extensions):
            if fnmatch.fnmatch(path.name, pattern):
                results.append(SearchResult(
                    path=str(path),
                    line_number=None,
                    line_content=None,
                    match_type="filename",
                ))
        return results

    # ── Text search ────────────────────────────────────────────────────────────

    def search_text(
        self,
        root: Path,
        query: str,
        extensions: Optional[List[str]] = None,
        case_sensitive: bool = False,
    ) -> List[SearchResult]:
        """
        Searches file contents for a text string, returning matching lines.

        Args:
            root:           Starting directory.
            query:          Text string to find.
            extensions:     Optional list of extensions to restrict search.
            case_sensitive: Whether the match is case-sensitive.
        """
        results: List[SearchResult] = []
        search_term = query if case_sensitive else query.lower()

        for path in self._iter_files(root, extensions):
            # Skip files that are too large
            try:
                if path.stat().st_size > self._max_file_size:
                    continue
            except OSError:
                continue

            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except (OSError, PermissionError):
                continue

            for lineno, line in enumerate(text.splitlines(), start=1):
                hay = line if case_sensitive else line.lower()
                if search_term in hay:
                    results.append(SearchResult(
                        path=str(path),
                        line_number=lineno,
                        line_content=line.rstrip(),
                        match_type="content",
                    ))

        return results
