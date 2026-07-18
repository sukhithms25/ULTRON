import os
import yaml
from typing import Dict
from app.utils.logging import get_logger

logger = get_logger("app.permissions.policies")

class PermissionPolicies:
    """
    Parses and checks dynamic permission scopes against configurations.
    """
    def __init__(self, policy_path: str = None):
        if not policy_path:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            policy_path = os.path.join(base_dir, "permissions_policy.yaml")
        self.policy_path = policy_path
        self._policies: Dict[str, Dict[str, bool]] = {}

    def load_policies(self) -> None:
        logger.info(f"Loading permissions policy rules from: '{self.policy_path}'")
        if not os.path.exists(self.policy_path):
            logger.warning(f"Permissions policy file not found at: '{self.policy_path}'. Running with empty policy restrictions.")
            return

        try:
            with open(self.policy_path, "r") as f:
                self._policies = yaml.safe_load(f) or {}
            logger.info("Permissions policy rules compiled successfully.")
        except Exception as e:
            logger.error(f"Error parsing permissions policy at {self.policy_path}: {e}")

    def check_plugin_permission(self, plugin_name: str, permission: str) -> bool:
        plugin_policy = self._policies.get(plugin_name, {})
        allowed = plugin_policy.get(permission, False)
        if not allowed:
            logger.warning(f"Policy Violation: Plugin '{plugin_name}' requested blocked permission scope '{permission}'")
        else:
            logger.info(f"Policy Verification: Plugin '{plugin_name}' verified for permission '{permission}'")
        return allowed
