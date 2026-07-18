from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

class ProcessIdentity(BaseModel):
    """Immutable representation of process ownership trace properties."""
    uuid: str
    parent_uuid: Optional[str] = None
    startup_time: float
    name: str = "specter-os"

class ResourceDescriptor(BaseModel):
    """Registry descriptor for system-managed file handles or processes."""
    resource_id: str
    resource_type: str
    name: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class PlatformDescriptor(BaseModel):
    """Isolates underlying host operating system information."""
    os_name: str
    os_version: str
    python_version: str
    arch: str
    env_flags: Dict[str, str] = Field(default_factory=dict)
