import time
import uuid
from abc import ABC, abstractmethod
from app.perception.schemas import SensorMetadata, Observation, ObservationState

class BaseSensor(ABC):
    """Abstract base class governing all telemetry sensors."""

    def __init__(self, name: str, priority: str = "MEDIUM"):
        self._name = name
        self._priority = priority
        self._is_active = False

    @abstractmethod
    def start(self) -> None:
        """Starts monitoring activities."""
        self._is_active = True

    @abstractmethod
    def stop(self) -> None:
        """Stops monitoring activities."""
        self._is_active = False

    @abstractmethod
    def sense(self) -> Observation:
        """Polls sensor telemetry and constructs a raw observation."""
        pass

    def is_active(self) -> bool:
        """Returns active state status."""
        return self._is_active

    @abstractmethod
    def metadata(self) -> SensorMetadata:
        """Advertises metadata and capabilities."""
        pass

    def create_observation(self, payload: dict, confidence: float = 1.0) -> Observation:
        """Helper to create a properly configured Observation."""
        return Observation(
            id=f"obs-{uuid.uuid4().hex[:6]}",
            sensor_name=self._name,
            timestamp=time.time(),
            state=ObservationState.CREATED,
            payload=payload,
            confidence=confidence,
            priority=self._priority
        )
