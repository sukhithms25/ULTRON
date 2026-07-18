import time
from enum import Enum
from typing import Optional, List, Callable
from app.kernel.clock import Clock, SystemClock
from app.kernel.identity import IdentityProvider
from app.kernel.platform import PlatformDetector
from app.kernel.signals import CancellationToken, SignalHandler
from app.kernel.resource_manager import ResourceManager
from app.kernel.schemas import ProcessIdentity, PlatformDescriptor
from app.kernel.version import VERSION
from app.kernel.exceptions import KernelException

class KernelState(str, Enum):
    CREATED = "CREATED"
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    STOPPED = "STOPPED"

class Kernel:
    """The lowest platform layer in Specter. Owns boot, clock, identity, signals, and resource lifecycle."""

    def __init__(self, clock: Optional[Clock] = None):
        self._state = KernelState.CREATED
        self._clock = clock or SystemClock()
        self._identity = IdentityProvider()
        self._resources = ResourceManager()
        self._process_identity: Optional[ProcessIdentity] = None
        self._platform: Optional[PlatformDescriptor] = None
        self._cancellation_token = CancellationToken()
        self._signal_handler = SignalHandler(self._cancellation_token)
        self._shutdown_hooks: List[Callable[[], None]] = []

    # ── Properties ────────────────────────────────────────────────────────────

    @property
    def state(self) -> KernelState:
        return self._state

    @property
    def version(self) -> str:
        return VERSION

    @property
    def process_identity(self) -> Optional[ProcessIdentity]:
        return self._process_identity

    @property
    def platform(self) -> Optional[PlatformDescriptor]:
        return self._platform

    @property
    def resources(self) -> ResourceManager:
        return self._resources

    @property
    def clock(self) -> Clock:
        return self._clock

    @property
    def cancellation_token(self) -> CancellationToken:
        return self._cancellation_token

    @property
    def is_running(self) -> bool:
        return self._state == KernelState.RUNNING

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def boot(self) -> None:
        """Runs startup sequence: initializes identity, platform, signal handlers."""
        if self._state != KernelState.CREATED:
            raise KernelException(f"Cannot boot from state '{self._state.value}'")

        self._state = KernelState.STARTING

        self._process_identity = ProcessIdentity(
            uuid=self._identity.generate_uuid(),
            startup_time=self._clock.now_timestamp(),
            name="specter-os"
        )
        self._platform = PlatformDetector.detect_platform()
        self._signal_handler.register()
        self._state = KernelState.RUNNING

    def register_shutdown_hook(self, hook: Callable[[], None]) -> None:
        """Registers callable invoked during shutdown sequence."""
        self._shutdown_hooks.append(hook)

    def shutdown(self) -> None:
        """Coordinates graceful shutdown, releasing resources and restoring signals."""
        if self._state not in (KernelState.RUNNING, KernelState.STARTING):
            return

        self._state = KernelState.STOPPING
        self._cancellation_token.cancel()

        for hook in reversed(self._shutdown_hooks):
            try:
                hook()
            except Exception:
                pass

        self._resources.release_all()
        self._signal_handler.restore()
        self._state = KernelState.STOPPED

    def health(self) -> dict:
        """Returns a minimal health status dict for diagnostic visibility."""
        return {
            "status": self._state.value,
            "version": self.version,
            "uptime": (
                self._clock.now_timestamp() - self._process_identity.startup_time
                if self._process_identity else 0.0
            ),
        }
