from abc import ABC, abstractmethod

class PermissionManager(ABC):
    """
    Contract interface for validating system tool execution permissions.
    """
    @abstractmethod
    def check_permission(self, action: str, target: str) -> bool:
        """
        Validates if an action prefix or file target is allowed to run.
        """
        pass

    @abstractmethod
    def grant_permission(self, action: str, target: str) -> None:
        """
        Registers a permission allowance rule in the session.
        """
        pass

    @abstractmethod
    def revoke_permission(self, action: str, target: str) -> None:
        """
        Deletes a permission rule.
        """
        pass
