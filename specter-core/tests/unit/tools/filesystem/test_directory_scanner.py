import pytest
from pathlib import Path
from app.tools.filesystem.directory_scanner import DirectoryScanner, DEFAULT_IGNORE_DIRS


@pytest.fixture
def project_dir(tmp_path):
    """Creates a mock project directory structure."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("# main")
    (tmp_path / "src" / "utils.py").write_text("# utils")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_main.py").write_text("# tests")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("gitconfig")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "lib.js").write_text("// lib")
    (tmp_path / "README.md").write_text("# Readme")
    return tmp_path


def test_shallow_scan_lists_top_level(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=False)
    names = {e.name for e in scan.entries}
    assert "README.md" in names
    assert "src" in names


def test_hidden_directories_excluded(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=True)
    names = {e.name for e in scan.entries}
    assert ".git" not in names
    assert "config" not in names  # inside .git


def test_node_modules_excluded(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=True)
    names = {e.name for e in scan.entries}
    assert "node_modules" not in names
    assert "lib.js" not in names


def test_recursive_finds_nested_files(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=True)
    names = {e.name for e in scan.entries}
    assert "main.py" in names
    assert "utils.py" in names
    assert "test_main.py" in names


def test_file_and_directory_counts(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=True)
    assert scan.total_files >= 4  # main.py, utils.py, test_main.py, README.md
    assert scan.total_directories >= 2  # src, tests


def test_total_size_is_positive(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir, recursive=True)
    assert scan.total_size_bytes > 0


def test_root_is_set_correctly(project_dir):
    scanner = DirectoryScanner()
    scan = scanner.scan(project_dir)
    assert scan.root == str(project_dir)


def test_custom_ignore_dirs(tmp_path):
    (tmp_path / "custom_ignore").mkdir()
    (tmp_path / "custom_ignore" / "file.py").write_text("x")
    (tmp_path / "keep").mkdir()
    (tmp_path / "keep" / "file.py").write_text("y")
    scanner = DirectoryScanner(ignore_dirs={"custom_ignore"})
    scan = scanner.scan(tmp_path, recursive=True)
    names = {e.name for e in scan.entries}
    assert "custom_ignore" not in names
    assert "keep" in names
