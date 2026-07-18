import signal
from typing import List, Callable, Any

class CancellationToken:
    """Cooperative cancellation token communicating cancel commands to tasks."""

    def __init__(self):
        self._cancelled = False
        self._callbacks: List[Callable[[], None]] = []

    @property
    def is_cancellation_requested(self) -> bool:
        """Returns True if cancel was commanded."""
        return self._cancelled

    def cancel(self) -> None:
        """Triggers cancellation flag and invokes registered callbacks."""
        if not self._cancelled:
            self._cancelled = True
            for callback in self._callbacks:
                try:
                    callback()
                except Exception:
                    pass

    def register_callback(self, callback: Callable[[], None]) -> None:
        """Saves a cleanup callback executed immediately when cancelled."""
        if self._cancelled:
            try:
                callback()
            except Exception:
                pass
        else:
            self._callbacks.append(callback)


class SignalHandler:
    """Registers handlers for OS signals (SIGINT, SIGTERM) to trigger cancellation."""

    def __init__(self, token: CancellationToken):
        self.token = token
        self._original_sigint = None
        self._original_sigterm = None

    def register(self) -> None:
        """Captures system signals and routes them to the cooperative token."""
        try:
            self._original_sigint = signal.signal(signal.SIGINT, self._handle_signal)
            self._original_sigterm = signal.signal(signal.SIGTERM, self._handle_signal)
        except (ValueError, AttributeError):
            # Fails gracefully if not executed in the main thread (like some unit tests)
            pass

    def restore(self) -> None:
        """Restores original OS signal handlers."""
        try:
            if self._original_sigint:
                signal.signal(signal.SIGINT, self._original_sigint)
            if self._original_sigterm:
                signal.signal(signal.SIGTERM, self._original_sigterm)
        except (ValueError, AttributeError):
            pass

    def _handle_signal(self, signum: int, frame: Any) -> None:
        self.token.cancel()
