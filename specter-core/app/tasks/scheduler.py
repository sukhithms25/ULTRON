from abc import ABC, abstractmethod
from typing import List, Optional
from .definitions import Task
from .graph import TaskGraph
from app.utils.logging import get_logger

logger = get_logger("app.tasks.scheduler")

class Scheduler(ABC):
    @abstractmethod
    def schedule(self, graph: TaskGraph) -> List[Task]:
        pass

    @abstractmethod
    def next_task(self, graph: TaskGraph) -> Optional[Task]:
        pass

class DependencyScheduler(Scheduler):
    def schedule(self, graph: TaskGraph) -> List[Task]:
        logger.info(f"Scheduling complete execution list for goal graph: {graph.goal_id}")
        order = graph.resolve_execution_order()
        scheduled_tasks = [graph.tasks[tid] for tid in order]
        logger.info(f"Scheduled execution plan order: {[t.name for t in scheduled_tasks]}")
        return scheduled_tasks

    def next_task(self, graph: TaskGraph) -> Optional[Task]:
        ready = graph.get_ready_tasks()
        if ready:
            ready.sort(key=lambda t: t.priority, reverse=True)
            logger.info(f"Next task selected: '{ready[0].name}' (Priority: {ready[0].priority})")
            return ready[0]
        return None
