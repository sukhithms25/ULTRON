from typing import Callable, List

class EventLoop:
    """Mock execution event loop wrapper for scheduling tasks."""

    def __init__(self):
        self._is_running = False
        self._tasks: List[Callable[[], None]] = []

    def start(self) -> None:
        """Starts the mock loop cycles."""
        self._is_running = True

    def stop(self) -> None:
        """Stops the mock loop cycles."""
        self._is_running = False

    def is_running(self) -> bool:
        """Returns loop active state."""
        return self._is_running

    def post_task(self, task: Callable[[], None]) -> None:
        """Pushes task execution callback onto the cycle stack."""
        self._tasks.append(task)
        if self._is_running:
            # Under mock architecture mode, execute immediately in sync
            try:
                task()
            except Exception:
                pass
