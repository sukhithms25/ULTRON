import os
import sys
import platform
from app.kernel.schemas import PlatformDescriptor

class PlatformDetector:
    """Isolates host platform checks from sideway package imports."""

    @staticmethod
    def detect_platform() -> PlatformDescriptor:
        """Evaluates hardware architectures, python compilation, and env states."""
        return PlatformDescriptor(
            os_name=os.name,
            os_version=platform.version(),
            python_version=sys.version,
            arch=platform.machine(),
            env_flags={
                "PATH": os.getenv("PATH", ""),
                "PYTHONPATH": os.getenv("PYTHONPATH", "")
            }
        )
