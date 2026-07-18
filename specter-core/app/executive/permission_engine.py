import os
import yaml
from typing import Dict, Any
from app.executive.schemas import ActionRequest, ApprovalLevel
from app.executive.exceptions import PermissionDeniedException

class PermissionEngine:
    """Matches ActionRequests against deterministic system permissions."""

    def __init__(self, workspace_root: str = "E:\\BUILD\\ULTRON"):
        self.workspace_root = os.path.abspath(workspace_root)
        self.policy_cache: Dict[str, Any] = {}
        self._load_policy()

    def _load_policy(self) -> None:
        """Loads permission configurations from permissions_policy.yaml if available."""
        policy_path = os.path.join(self.workspace_root, "specter-core", "permissions_policy.yaml")
        if os.path.exists(policy_path):
            try:
                with open(policy_path, "r") as f:
                    self.policy_cache = yaml.safe_load(f) or {}
            except Exception:
                pass

    def check_permission(self, request: ActionRequest) -> ApprovalLevel:
        """
        Validates if request is permitted.
        Returns the required ApprovalLevel.
        Raises PermissionDeniedException if DENY is matched.
        """
        tool = request.tool.lower()
        params = request.parameters
        
        # 1. Path Boundary Checking
        if "path" in params:
            target_path = os.path.abspath(params["path"])
            if not target_path.startswith(self.workspace_root):
                # Access outside workspace root is DENIED immediately
                raise PermissionDeniedException(
                    f"Access Denied: Path '{target_path}' is outside workspace root '{self.workspace_root}'."
                )

        # 2. Command Checks
        if tool == "terminaltool":
            command = params.get("command", "").strip()
            # Block risky command injection characters
            if ";" in command or "&&" in command or "|" in command:
                return ApprovalLevel.DENY
            # Destructive commands require higher verification
            if "rm " in command or "del " in command:
                return ApprovalLevel.ADMIN_CONFIRM
            return ApprovalLevel.USER_CONFIRM

        # 3. File Operations
        if tool == "filetool":
            action = params.get("action", "read").lower()
            if action in ["write", "delete"]:
                return ApprovalLevel.USER_CONFIRM
            return ApprovalLevel.AUTO

        return ApprovalLevel.AUTO
