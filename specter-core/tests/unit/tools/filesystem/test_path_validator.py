import os
import pytest
from pathlib import Path
from app.tools.filesystem.path_validator import PathValidator
from app.tools.filesystem.exceptions import (
    PathTraversalException,
    WorkspaceViolationException,
    PathNotFoundException,
)


@pytest.fixture
def workspace(tmp_path):
    # Create a minimal workspace
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("# main")
    (tmp_path / "README.md").write_text("# Readme")
    return tmp_path


def test_valid_path_returns_resolved(workspace):
    v = PathValidator(str(workspace))
    result = v.validate("README.md")
    assert result.name == "README.md"
    assert result.exists()


def test_absolute_valid_path(workspace):
    v = PathValidator(str(workspace))
    abs_path = str(workspace / "README.md")
    result = v.validate(abs_path)
    assert result.name == "README.md"


def test_path_traversal_blocked(workspace):
    v = PathValidator(str(workspace))
    with pytest.raises(PathTraversalException):
        v.validate("../outside")


def test_nested_traversal_blocked(workspace):
    v = PathValidator(str(workspace))
    with pytest.raises(PathTraversalException):
        v.validate("src/../../outside")


def test_workspace_violation_blocked(workspace, tmp_path):
    # Create a file outside workspace
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("secret")
    v = PathValidator(str(workspace))
    with pytest.raises((WorkspaceViolationException, PathTraversalException)):
        v.validate(str(outside))


def test_missing_path_raises(workspace):
    v = PathValidator(str(workspace))
    with pytest.raises(PathNotFoundException):
        v.validate("does_not_exist.py")


def test_is_within_workspace_true(workspace):
    v = PathValidator(str(workspace))
    assert v.is_within_workspace(workspace / "README.md") is True


def test_is_within_workspace_false(workspace, tmp_path):
    v = PathValidator(str(workspace))
    outside = tmp_path.parent / "other.txt"
    assert v.is_within_workspace(outside) is False


def test_workspace_root_property(workspace):
    v = PathValidator(str(workspace))
    assert v.workspace_root == workspace.resolve()
