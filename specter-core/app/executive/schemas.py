from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ActionState(str, Enum):
    """Execution state machine values for active actions."""
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    WAITING_PERMISSION = "WAITING_PERMISSION"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    SCHEDULED = "SCHEDULED"
    RUNNING = "RUNNING"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"

class ApprovalLevel(str, Enum):
    """Risk tier gates governing tool execution."""
    AUTO = "AUTO"
    USER_CONFIRM = "USER_CONFIRM"
    ADMIN_CONFIRM = "ADMIN_CONFIRM"
    DENY = "DENY"

class ExecutionPolicy(BaseModel):
    """Configured execution and recovery guidelines for an action."""
    requires_approval: bool = True
    allow_parallel: bool = False
    timeout: int = 60
    max_retries: int = 3
    rollback_strategy: str = "none"  # e.g., "compensate", "none"
    audit_level: str = "default"      # e.g., "default", "verbose"
    validation_required: bool = True

class ActionRequest(BaseModel):
    """Payload representing a tool invocation request."""
    id: str
    tool: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    required_permissions: List[str] = Field(default_factory=list)
    policy: ExecutionPolicy = Field(default_factory=ExecutionPolicy)
    state: ActionState = ActionState.CREATED

class ActionResult(BaseModel):
    """The outcome of executing a tool action request."""
    status: str  # e.g. "success", "failure"
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    validation_valid: bool = True

class ApprovalRequest(BaseModel):
    """Human-in-the-loop validation request wrapper."""
    id: str
    action_id: str
    required_level: ApprovalLevel
    status: str = "PENDING"  # PENDING, APPROVED, REJECTED
    rationale: str
    user_notes: Optional[str] = None

class PermissionScope(BaseModel):
    """Permission checking range bounds."""
    resource_path: str
    operation: str  # read, write, execute

class AuditRecord(BaseModel):
    """Structured audit track record saved on local disk."""
    timestamp: float
    action_id: str
    agent_id: str
    approval_level: str
    status: str
    result: Dict[str, Any] = Field(default_factory=dict)

class WorkflowState(BaseModel):
    """Current state of a DAG execution workflow."""
    graph_id: str
    task_status: Dict[str, str] = Field(default_factory=dict)
    executed_steps: List[str] = Field(default_factory=list)
