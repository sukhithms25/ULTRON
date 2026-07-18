from abc import ABC, abstractmethod

class Planner(ABC):
    """
    Contract interface for compiling and managing agent execution plans.
    """
    @abstractmethod
    def create_plan(self, prompt: str) -> dict:
        """
        Compiles a list of sequential steps to resolve a user request prompt.
        """
        pass

    @abstractmethod
    def execute_plan(self, plan: dict) -> dict:
        """
        Routes the compiled plan steps to execution runtimes.
        """
        pass

    @abstractmethod
    def cancel_plan(self, plan_id: str) -> bool:
        """
        Interrupts and cancels a running plan process.
        """
        pass

    @abstractmethod
    def resume_plan(self, plan_id: str) -> dict:
        """
        Resumes a paused or cancelled execution plan.
        """
        pass

    @abstractmethod
    def validate_plan(self, plan: dict) -> bool:
        """
        Validates step dependencies and configurations before execution starts.
        """
        pass
