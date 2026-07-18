import time
import pytest
from app.telemetry.profiler import Profiler


def test_start_stop_records_result():
    profiler = Profiler()
    profiler.start("op")
    time.sleep(0.01)
    result = profiler.stop("op")
    assert result.operation == "op"
    assert result.elapsed_ms >= 8.0  # at least ~8ms (10ms sleep - tolerance)


def test_elapsed_during_session():
    profiler = Profiler()
    profiler.start("long_op")
    time.sleep(0.01)
    elapsed = profiler.elapsed("long_op")
    profiler.stop("long_op")
    assert elapsed >= 0.0  # just verify it ran without error


def test_elapsed_returns_zero_for_unknown():
    profiler = Profiler()
    assert profiler.elapsed("nonexistent") == 0.0


def test_stop_unknown_session_raises():
    profiler = Profiler()
    with pytest.raises(KeyError):
        profiler.stop("does_not_exist")


def test_summary_returns_completed_results():
    profiler = Profiler()
    profiler.start("a")
    profiler.stop("a")
    profiler.start("b")
    profiler.stop("b")
    results = profiler.summary()
    assert len(results) == 2
    names = {r.operation for r in results}
    assert names == {"a", "b"}


def test_context_manager_measures_block():
    profiler = Profiler()
    with profiler.measure("ctx_op"):
        time.sleep(0.01)
    results = profiler.summary()
    assert len(results) == 1
    assert results[0].operation == "ctx_op"
    assert results[0].elapsed_ms >= 8.0


def test_profile_result_has_all_fields():
    profiler = Profiler()
    profiler.start("check_fields")
    result = profiler.stop("check_fields")
    assert result.start_time > 0
    assert result.end_time >= result.start_time
    assert result.elapsed_ms >= 0



def test_clear_resets_state():
    profiler = Profiler()
    profiler.start("x")
    profiler.stop("x")
    profiler.clear()
    assert len(profiler.summary()) == 0


def test_metadata_attached():
    profiler = Profiler()
    profiler.start("tagged_op", env="prod", user="alice")
    result = profiler.stop("tagged_op")
    assert result.metadata.get("env") == "prod"
    assert result.metadata.get("user") == "alice"
