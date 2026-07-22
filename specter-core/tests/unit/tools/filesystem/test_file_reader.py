import pytest
from pathlib import Path
from app.tools.filesystem.file_reader import FileReader, is_binary
from app.tools.filesystem.exceptions import BinaryFileException, FileSizeLimitException


@pytest.fixture
def text_file(tmp_path):
    f = tmp_path / "hello.py"
    f.write_text("def main():\n    pass\n")
    return f


@pytest.fixture
def large_file(tmp_path):
    f = tmp_path / "large.txt"
    f.write_bytes(b"a" * (6 * 1024 * 1024))  # 6 MB
    return f


@pytest.fixture
def binary_file(tmp_path):
    f = tmp_path / "image.png"
    f.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    return f


@pytest.fixture
def null_binary(tmp_path):
    f = tmp_path / "data.bin"
    f.write_bytes(b"\x00\x01\x02\x03" * 100)
    return f


def test_reads_text_file_successfully(text_file):
    reader = FileReader()
    result = reader.read(text_file)
    assert "def main" in result.content
    assert result.line_count == 2
    assert result.size_bytes > 0


def test_binary_detection_via_magic_bytes(binary_file):
    assert is_binary(binary_file) is True


def test_binary_file_raises(binary_file):
    reader = FileReader()
    with pytest.raises(BinaryFileException):
        reader.read(binary_file)


def test_null_byte_binary_detection(null_binary):
    assert is_binary(null_binary) is True


def test_large_file_raises(large_file):
    reader = FileReader(max_file_size=1 * 1024 * 1024)  # 1 MB
    with pytest.raises(FileSizeLimitException):
        reader.read(large_file)


def test_binary_extension_detection(tmp_path):
    exe = tmp_path / "app.exe"
    exe.write_bytes(b"MZ" + b"\x00" * 100)
    assert is_binary(exe) is True


def test_pyc_extension_detected_as_binary(tmp_path):
    pyc = tmp_path / "module.pyc"
    pyc.write_bytes(b"\x55\xaa" * 50)
    assert is_binary(pyc) is True


def test_text_file_not_binary(text_file):
    assert is_binary(text_file) is False


def test_line_count_correct(tmp_path):
    f = tmp_path / "lines.txt"
    f.write_text("one\ntwo\nthree\n")
    reader = FileReader()
    result = reader.read(f)
    assert result.line_count == 3


def test_encoding_is_utf8(text_file):
    reader = FileReader()
    result = reader.read(text_file)
    assert result.encoding == "utf-8"
