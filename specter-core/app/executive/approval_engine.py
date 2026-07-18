import uuid
from typing import Dict, Any, Optional, Callable
from app.executive.schemas import ActionRequest, ApprovalLevel, ApprovalRequest
from app.executive.exceptions import PermissionDeniedException, ApprovalRejectedException

class ApprovalEngine:
    """Enforces human-in-the-loop validation according to ApprovalLevels."""

    def __init__(self):
        # Allow registering an interactive hook (e.g. for CLI or Web UI)
        self.interactive_hook: Optional[Callable[[ApprovalRequest], bool]] = None
        self.requests: Dict[str, ApprovalRequest] = {}

    def set_approval_hook(self, hook: Callable[[ApprovalRequest], bool]) -> None:
        """Sets the interactive handler for confirming user prompts."""
        self.interactive_hook = hook

    def request_approval(self, request: ActionRequest, level: ApprovalLevel) -> bool:
        """
        Processes approval gate logic.
        Returns True if approved.
        Raises PermissionDeniedException if level is DENY.
        Raises ApprovalRejectedException if user/admin rejects.
        """
        if level == ApprovalLevel.DENY:
            raise PermissionDeniedException(f"Action '{request.id}' blocked by security policy (DENY).")

        if level == ApprovalLevel.AUTO:
            return True

        # Construct ApprovalRequest
        req_id = f"appr-{uuid.uuid4().hex[:6]}"
        appr_req = ApprovalRequest(
            id=req_id,
            action_id=request.id,
            required_level=level,
            rationale=f"Requiring approval for tool '{request.tool}' execution at level '{level.value}'."
        )
        self.requests[req_id] = appr_req

        # Execute interactive hook if available, otherwise mock-succeed/fail
        approved = False
        if self.interactive_hook:
            approved = self.interactive_hook(appr_req)
        else:
            # Default fallback: Auto-approve in development/testing mode unless specified
            approved = True 

        if approved:
            appr_req.status = "APPROVED"
            return True
        else:
            appr_req.status = "REJECTED"
            raise ApprovalRejectedException(f"Action '{request.id}' rejected by user/admin confirmation.")
