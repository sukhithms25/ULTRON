import pytest
from pathlib import Path
from app.tools.filesystem.metadata import MetadataProvider
from app.tools.filesystem.schemas import FileType


@pytest.fixture
def text_file(tmp_path):
    f = tmp_path / "hello.py"
    f.write_text("def main():\n    pass\n")
    return f


@pytest.fixture
def binary_file(tmp_path):
    f = tmp_path / "image.png"
    f.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    return f


@pytest.fixture
def directory(tmp_path):
    d = tmp_path / "src"
    d.mkdir()
    return d


def test_metadata_name(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.name == "hello.py"


def test_metadata_extension(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.extension == ".py"


def test_metadata_size(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.size_bytes > 0


def test_metadata_timestamps(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.created_time > 0
    assert meta.modified_time > 0


def test_metadata_permissions(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert isinstance(meta.permissions, str)
    assert len(meta.permissions) >= 9


def test_metadata_sha256_generated(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file, compute_hash=True)
    assert meta.sha256 is not None
    assert len(meta.sha256) == 64  # SHA-256 is 64 hex chars


def test_metadata_sha256_deterministic(text_file):
    provider = MetadataProvider()
    meta1 = provider.get(text_file)
    meta2 = provider.get(text_file)
    assert meta1.sha256 == meta2.sha256


def test_metadata_sha256_skipped(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file, compute_hash=False)
    assert meta.sha256 is None


def test_metadata_text_file_type(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.file_type == FileType.TEXT
    assert meta.is_binary is False


def test_metadata_binary_file_type(binary_file):
    provider = MetadataProvider()
    meta = provider.get(binary_file)
    assert meta.file_type == FileType.BINARY
    assert meta.is_binary is True


def test_metadata_directory_type(directory):
    provider = MetadataProvider()
    meta = provider.get(directory)
    assert meta.file_type == FileType.DIRECTORY


def test_metadata_line_count_for_text(text_file):
    provider = MetadataProvider()
    meta = provider.get(text_file)
    assert meta.line_count is not None
    assert meta.line_count == 2


def test_metadata_no_line_count_for_binary(binary_file):
    provider = MetadataProvider()
    meta = provider.get(binary_file)
    assert meta.line_count is None
