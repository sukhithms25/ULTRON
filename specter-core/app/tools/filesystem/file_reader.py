from pathlib import Path
from typing import Optional

from app.tools.filesystem.exceptions import BinaryFileException, FileSizeLimitException
from app.tools.filesystem.schemas import FileContent

# Default maximum file size: 5 MB
DEFAULT_MAX_FILE_SIZE = 5 * 1024 * 1024

# Common binary signatures (magic bytes)
_BINARY_SIGNATURES = [
    b"\x7fELF",       # ELF executables
    b"MZ",            # Windows PE executables
    b"\x89PNG",       # PNG images
    b"\xff\xd8\xff",  # JPEG images
    b"GIF8",          # GIF images
    b"\x1f\x8b",      # gzip
    b"PK\x03\x04",    # ZIP / jar / docx etc.
    b"\x00\x00\x00",  # null-heavy binary
    b"\xca\xfe\xba\xbe",  # Java class
    b"\xef\xbb\xbf",  # UTF-8 BOM (not binary, but flag it)
]

# Filename extensions that are always treated as binary
BINARY_EXTENSIONS = frozenset([
    ".pyc", ".pyo", ".exe", ".dll", ".so", ".dylib",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp",
    ".mp3", ".mp4", ".avi", ".mov", ".mkv", ".wav",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".rar", ".7z",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".class", ".jar", ".wasm", ".bin", ".dat",
    ".ttf", ".otf", ".woff", ".woff2",
    ".db", ".sqlite", ".sqlite3",
])


def is_binary(path: Path, sample_size: int = 8192) -> bool:
    """
    Returns True if the file appears to be binary.

    Detection strategy:
      1. Extension-based fast path.
      2. Magic byte signature check.
      3. Null-byte heuristic on first ``sample_size`` bytes.
    """
    ext = path.suffix.lower()
    if ext in BINARY_EXTENSIONS:
        return True

    try:
        with path.open("rb") as fh:
            sample = fh.read(sample_size)
    except OSError:
        return True  # If unreadable, treat as binary to be safe

    # Magic byte check
    for sig in _BINARY_SIGNATURES:
        if sample.startswith(sig):
            return True

    # Null byte heuristic
    if b"\x00" in sample:
        return True

    return False


class FileReader:
    """
    Read UTF-8 text files safely within the Specter filesystem sandbox.

    Features:
      - Binary file detection (raises ``BinaryFileException``)
      - File size enforcement (raises ``FileSizeLimitException``)
      - Line counting
      - Partial/truncated reads (future-ready: ``max_bytes`` parameter)
    """

    def __init__(self, max_file_size: int = DEFAULT_MAX_FILE_SIZE):
        self._max_file_size = max_file_size

    @property
    def max_file_size(self) -> int:
        return self._max_file_size

    def read(self, path: Path, max_bytes: Optional[int] = None) -> FileContent:
        """
        Reads a text file and returns a ``FileContent`` record.

        Args:
            path:      Resolved, validated ``Path`` object.
            max_bytes: Optional byte limit override (for partial reads).

        Raises:
            BinaryFileException:    If the file is detected as binary.
            FileSizeLimitException: If the file exceeds ``max_file_size``.
        """
        stat = path.stat()
        size_bytes = stat.st_size

        # Size guard
        limit = max_bytes or self._max_file_size
        if size_bytes > limit:
            raise FileSizeLimitException(
                f"File '{path}' is {size_bytes:,} bytes, which exceeds the "
                f"maximum of {limit:,} bytes."
            )

        # Binary detection
        if is_binary(path):
            raise BinaryFileException(
                f"File '{path}' appears to be a binary file and cannot be "
                f"read as text."
            )

        content = path.read_text(encoding="utf-8", errors="replace")
        line_count = content.count("\n") + (1 if content and not content.endswith("\n") else 0)

        return FileContent(
            path=str(path),
            content=content,
            encoding="utf-8",
            size_bytes=size_bytes,
            line_count=line_count,
            is_truncated=False,
        )
