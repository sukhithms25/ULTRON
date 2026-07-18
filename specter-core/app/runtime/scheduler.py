import heapq
from typing import Callable, List, Tuple, Any

class RuntimeScheduler:
    """Manages priority-based task scheduling queues."""

    def __init__(self):
        # Min heap storing tuples of (priority, task_index, task_callback)
        self._queue: List[Tuple[int, int, Callable[[], None]]] = []
        self._index = 0

    def schedule(self, priority: int, task: Callable[[], None]) -> None:
        """Pushes a task onto the priority heap queue."""
        heapq.heappush(self._queue, (priority, self._index, task))
        self._index += 1

    def execute_next(self) -> bool:
        """Pops and executes the highest priority task."""
        if not self._queue:
            return False
        priority, index, task = heapq.heappop(self._queue)
        try:
            task()
        except Exception:
            pass
        return True

    def clear(self) -> None:
        """Clears scheduled tasks."""
        self._queue.clear()
