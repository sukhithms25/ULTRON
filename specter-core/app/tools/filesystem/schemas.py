from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum


class FileType(str, Enum):
    TEXT = "TEXT"
    BINARY = "BINARY"
    DIRECTORY = "DIRECTORY"
    SYMLINK = "SYMLINK"
    UNKNOWN = "UNKNOWN"


class FilesystemOperation(str, Enum):
    READ = "read_file"
    LIST = "list_directory"
    SEARCH = "search"
    FIND = "find_files"
    METADATA = "metadata"
    TREE = "tree"


@dataclass
class FileMetadata:
    name: str
    path: str
    extension: str
    size_bytes: int
    created_time: float
    modified_time: float
    permissions: str
    file_type: FileType
    sha256: Optional[str] = None
    line_count: Optional[int] = None
    is_binary: bool = False


@dataclass
class DirectoryEntry:
    name: str
    path: str
    is_directory: bool
    size_bytes: int = 0
    child_count: int = 0


@dataclass
class DirectoryScan:
    root: str
    entries: List[DirectoryEntry] = field(default_factory=list)
    total_files: int = 0
    total_directories: int = 0
    total_size_bytes: int = 0
    depth: int = 0


@dataclass
class FileContent:
    path: str
    content: str
    encoding: str
    size_bytes: int
    line_count: int
    is_truncated: bool = False


@dataclass
class SearchResult:
    path: str
    line_number: Optional[int]
    line_content: Optional[str]
    match_type: str  # "filename" | "content"


@dataclass
class TreeNode:
    name: str
    path: str
    is_directory: bool
    children: List["TreeNode"] = field(default_factory=list)
    size_bytes: int = 0
