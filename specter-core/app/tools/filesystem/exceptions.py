class FilesystemException(Exception):
    """Base exception for all filesystem tool operations."""


class PathTraversalException(FilesystemException):
    """Raised when a path escapes the workspace sandbox (e.g. '../../../etc/passwd')."""


class WorkspaceViolationException(FilesystemException):
    """Raised when the resolved path lies outside the allowed workspace root."""


class PathNotFoundException(FilesystemException):
    """Raised when a requested path does not exist on disk."""


class BinaryFileException(FilesystemException):
    """Raised when text-mode read is attempted on a binary file."""


class FileSizeLimitException(FilesystemException):
    """Raised when a file exceeds the configured maximum read size."""


class ForbiddenOperationException(FilesystemException):
    """Raised when a write, delete, rename, copy, move, or chmod is attempted."""


class SymlinkException(FilesystemException):
    """Raised when a symlink resolves outside the workspace root."""


class SearchException(FilesystemException):
    """Raised when a search operation encounters an unrecoverable error."""
