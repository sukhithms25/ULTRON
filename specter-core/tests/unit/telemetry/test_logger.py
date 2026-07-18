import pytest
from app.telemetry.logger import Logger
from app.telemetry.schemas import LogLevel, LogRecord


def make_capture_logger(subsystem="test") -> tuple:
    captured = []
    logger = Logger(subsystem=subsystem, min_level=LogLevel.DEBUG, handlers=[captured.append])
    return logger, captured


def test_debug_message_captured():
    logger, captured = make_capture_logger()
    logger.debug("hello debug")
    assert len(captured) == 1
    assert captured[0].level == LogLevel.DEBUG
    assert captured[0].message == "hello debug"


def test_info_message_captured():
    logger, captured = make_capture_logger()
    logger.info("info msg")
    assert captured[0].level == LogLevel.INFO


def test_warning_captured():
    logger, captured = make_capture_logger()
    logger.warning("warn!")
    assert captured[0].level == LogLevel.WARNING


def test_error_captured():
    logger, captured = make_capture_logger()
    logger.error("error!")
    assert captured[0].level == LogLevel.ERROR


def test_critical_captured():
    logger, captured = make_capture_logger()
    logger.critical("boom")
    assert captured[0].level == LogLevel.CRITICAL


def test_subsystem_is_set():
    logger, captured = make_capture_logger(subsystem="memory")
    logger.info("x")
    assert captured[0].subsystem == "memory"


def test_metadata_attached():
    logger, captured = make_capture_logger()
    logger.info("with metadata", key="val", number=42)
    assert captured[0].metadata["key"] == "val"
    assert captured[0].metadata["number"] == 42


def test_trace_id_propagation():
    logger, captured = make_capture_logger()
    logger.bind_trace("trace-abc")
    logger.info("traced message")
    assert captured[0].trace_id == "trace-abc"


def test_explicit_trace_id_overrides_bound():
    logger, captured = make_capture_logger()
    logger.bind_trace("bound-trace")
    logger.info("msg", trace_id="explicit-trace")
    assert captured[0].trace_id == "explicit-trace"


def test_min_level_filters_debug():
    captured = []
    logger = Logger(subsystem="t", min_level=LogLevel.WARNING, handlers=[captured.append])
    logger.debug("silent")
    logger.info("also silent")
    logger.warning("this one")
    assert len(captured) == 1
    assert captured[0].level == LogLevel.WARNING


def test_records_stored():
    logger = Logger(subsystem="t", min_level=LogLevel.DEBUG, handlers=[])
    logger.info("a")
    logger.error("b")
    assert len(logger.records()) == 2


def test_clear_empties_records():
    logger = Logger(subsystem="t", min_level=LogLevel.DEBUG, handlers=[])
    logger.info("a")
    logger.clear()
    assert len(logger.records()) == 0


def test_timestamp_is_positive():
    logger, captured = make_capture_logger()
    logger.info("ts check")
    assert captured[0].timestamp > 0
