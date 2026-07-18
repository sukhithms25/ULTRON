import pytest
from app.kernel.clock import SystemClock, SimulatedClock

def test_system_clock_returns_positive_timestamp():
    clock = SystemClock()
    ts = clock.now_timestamp()
    assert ts > 0.0

def test_simulated_clock_initial_time():
    clock = SimulatedClock(initial_time=1000.0)
    assert clock.now_timestamp() == 1000.0

def test_simulated_clock_advance():
    clock = SimulatedClock(initial_time=0.0)
    clock.advance(5.5)
    assert clock.now_timestamp() == 5.5

def test_simulated_clock_sleep_advances():
    clock = SimulatedClock(initial_time=10.0)
    clock.sleep(3.0)
    assert clock.now_timestamp() == 13.0
