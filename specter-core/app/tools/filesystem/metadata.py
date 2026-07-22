import hashlib
import os
import stat
from pathlib import Path
from typing import Optional

from app.tools.filesystem.schemas import FileMetadata, FileType
from app.tools.filesystem.file_reader import is_binary


def _file_type(path: Path) -> FileType:
    if path.is_symlink():
        return FileType.SYMLINK
    if path.is_dir():
        return FileType.DIRECTORY
    if path.is_file():
        if is_binary(path):
            return FileType.BINARY
        return FileType.TEXT
    return FileType.UNKNOWN


def _permissions_str(path: Path) -> str:
    """Returns a Unix-style permissions string (e.g. '-rw-r--r--')."""
    try:
        mode = path.stat().st_mode
        return stat.filemode(mode)
    except OSError:
        return "----------"


def _sha256(path: Path) -> Optional[str]:
    """Computes SHA-256 hash of a file. Returns None on error."""
    try:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def _line_count(path: Path) -> Optional[int]:
    """Counts lines in a text file. Returns None for binary files."""
    if is_binary(path):
        return None
    try:
        return sum(1 for _ in path.open("r", encoding="utf-8", errors="replace"))
    except OSError:
        return None


class MetadataProvider:
    """
    Collects comprehensive filesystem metadata for a given path.

    Returns a ``FileMetadata`` dataclass containing name, extension,
    size, timestamps, permissions, file type, SHA-256, and line count.
    """

    def get(self, path: Path, compute_hash: bool = True) -> FileMetadata:
        """
        Computes and returns full metadata for the given path.

        Args:
            path:         Resolved, validated path.
            compute_hash: Whether to compute the SHA-256 digest.
        """
        try:
            st = path.stat()
        except OSError as exc:
            raise RuntimeError(f"Cannot stat path '{path}': {exc}") from exc

        ftype = _file_type(path)
        binary = ftype == FileType.BINARY

        return FileMetadata(
            name=path.name,
            path=str(path),
            extension=path.suffix.lower(),
            size_bytes=st.st_size,
            created_time=st.st_ctime,
            modified_time=st.st_mtime,
            permissions=_permissions_str(path),
            file_type=ftype,
            sha256=_sha256(path) if (compute_hash and path.is_file()) else None,
            line_count=_line_count(path) if path.is_file() else None,
            is_binary=binary,
        )
