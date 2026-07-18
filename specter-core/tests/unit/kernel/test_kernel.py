import pytest
from app.kernel.kernel import Kernel, KernelState
from app.kernel.clock import SimulatedClock
from app.kernel.exceptions import KernelException
from app.kernel.version import VERSION

def test_kernel_boots_successfully():
    kernel = Kernel(clock=SimulatedClock(initial_time=1000.0))
    assert kernel.state == KernelState.CREATED
    kernel.boot()
    assert kernel.state == KernelState.RUNNING

def test_kernel_process_identity_populated():
    kernel = Kernel(clock=SimulatedClock(initial_time=5000.0))
    kernel.boot()
    assert kernel.process_identity is not None
    assert kernel.process_identity.startup_time == 5000.0
    assert kernel.process_identity.name == "specter-os"

def test_kernel_platform_detected():
    kernel = Kernel(clock=SimulatedClock())
    kernel.boot()
    assert kernel.platform is not None
    assert len(kernel.platform.os_name) > 0

def test_kernel_version():
    kernel = Kernel()
    assert kernel.version == VERSION

def test_kernel_double_boot_raises():
    kernel = Kernel(clock=SimulatedClock())
    kernel.boot()
    with pytest.raises(KernelException):
        kernel.boot()

def test_kernel_shutdown_invokes_hooks():
    log = []
    kernel = Kernel(clock=SimulatedClock())
    kernel.boot()
    kernel.register_shutdown_hook(lambda: log.append("hook"))
    kernel.shutdown()
    assert log == ["hook"]
    assert kernel.state == KernelState.STOPPED

def test_kernel_health():
    kernel = Kernel(clock=SimulatedClock(initial_time=0.0))
    kernel.boot()
    h = kernel.health()
    assert h["status"] == "RUNNING"
    assert h["version"] == VERSION
    assert h["uptime"] >= 0.0

def test_kernel_cancellation_token_cancelled_on_shutdown():
    kernel = Kernel(clock=SimulatedClock())
    kernel.boot()
    assert not kernel.cancellation_token.is_cancellation_requested
    kernel.shutdown()
    assert kernel.cancellation_token.is_cancellation_requested
