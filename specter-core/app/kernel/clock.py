import time
from abc import ABC, abstractmethod

class Clock(ABC):
    """Abstract interface isolating time retrieval and sleeping for predictability."""

    @abstractmethod
    def now_timestamp(self) -> float:
        """Returns the current Unix timestamp in seconds."""
        pass

    @abstractmethod
    def sleep(self, seconds: float) -> None:
        """Suspends thread execution."""
        pass

class SystemClock(Clock):
    """Concrete wall-clock implementation utilizing real system time."""

    def now_timestamp(self) -> float:
        return time.time()

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

class SimulatedClock(Clock):
    """Manual ticks implementation for predictable time travels in unit tests."""

    def __init__(self, initial_time: float = 0.0):
        self._current_time = initial_time

    def now_timestamp(self) -> float:
        return self._current_time

    def advance(self, seconds: float) -> None:
        """Manual tick forward helper."""
        self._current_time += seconds

    def sleep(self, seconds: float) -> None:
        self.advance(seconds)
