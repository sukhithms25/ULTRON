import pytest
from pathlib import Path
from app.tools.filesystem.search import FileSearcher


@pytest.fixture
def code_dir(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "main.py").write_text("# TODO: fix this\ndef main():\n    pass\n")
    (src / "utils.py").write_text("def helper():\n    # TODO: implement\n    return None\n")
    (src / "config.json").write_text('{"key": "value"}\n')
    (src / "README.md").write_text("# Specter\nThis is the main project.\n")

    hidden = tmp_path / ".git"
    hidden.mkdir()
    (hidden / "config").write_text("gitconfig content")

    node = tmp_path / "node_modules"
    node.mkdir()
    (node / "lib.js").write_text("// TODO: this should not appear\n")

    return tmp_path


def test_find_files_by_glob(code_dir):
    searcher = FileSearcher()
    results = searcher.find_files(code_dir, "*.py")
    names = [Path(r.path).name for r in results]
    assert "main.py" in names
    assert "utils.py" in names


def test_find_files_excludes_hidden(code_dir):
    searcher = FileSearcher()
    results = searcher.find_files(code_dir, "*")
    paths = [r.path for r in results]
    assert not any(".git" in p for p in paths)


def test_find_files_excludes_node_modules(code_dir):
    searcher = FileSearcher()
    results = searcher.find_files(code_dir, "*")
    paths = [r.path for r in results]
    assert not any("node_modules" in p for p in paths)


def test_text_search_finds_todos(code_dir):
    searcher = FileSearcher()
    results = searcher.search_text(code_dir, "TODO")
    assert len(results) >= 2  # main.py and utils.py
    assert all(r.match_type == "content" for r in results)


def test_text_search_case_insensitive(code_dir):
    searcher = FileSearcher()
    results_lower = searcher.search_text(code_dir, "todo", case_sensitive=False)
    results_exact = searcher.search_text(code_dir, "TODO", case_sensitive=True)
    assert len(results_lower) == len(results_exact)


def test_text_search_line_numbers(code_dir):
    searcher = FileSearcher()
    results = searcher.search_text(code_dir, "TODO")
    assert all(r.line_number is not None for r in results)
    assert all(r.line_number >= 1 for r in results)


def test_text_search_excludes_node_modules(code_dir):
    searcher = FileSearcher()
    results = searcher.search_text(code_dir, "TODO")
    paths = [r.path for r in results]
    assert not any("node_modules" in p for p in paths)


def test_extension_filter_in_find(code_dir):
    searcher = FileSearcher()
    results = searcher.find_files(code_dir, "*", extensions=[".json"])
    names = [Path(r.path).name for r in results]
    assert "config.json" in names
    assert "main.py" not in names


def test_text_search_returns_line_content(code_dir):
    searcher = FileSearcher()
    results = searcher.search_text(code_dir, "TODO")
    assert all("TODO" in r.line_content for r in results)


def test_empty_query_returns_all_lines(code_dir):
    searcher = FileSearcher()
    results = searcher.search_text(code_dir, "")
    assert len(results) > 0
