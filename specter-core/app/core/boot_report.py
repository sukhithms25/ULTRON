from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class BootReport(BaseModel):
    """Diagnostic profile generated after successful composition root boots."""
    services_registered: List[str] = Field(default_factory=list)
    startup_time_seconds: float
    warnings: List[str] = Field(default_factory=list)
    dependency_graph: Dict[str, List[str]] = Field(default_factory=dict)
    configuration_source: str
    phase_events: List[str] = Field(default_factory=list)

class BootFailureReport(BaseModel):
    """Crash profile generated on Composition Root failure."""
    failed_phase: str
    error_message: str
    crashed_service_id: Optional[str] = None
    stack_trace: Optional[str] = None
    boot_report_so_far: Optional[BootReport] = None
