from typing import List, Dict, Set
from .definitions import Task, TaskStatus
from app.utils.logging import get_logger

logger = get_logger("app.tasks.graph")

class TaskGraph:
    def __init__(self, goal_id: str):
        self.goal_id = goal_id
        self.tasks: Dict[str, Task] = {}
        self.adjacency_list: Dict[str, Set[str]] = {}

    def add_task(self, task: Task) -> None:
        self.tasks[task.id] = task
        if task.id not in self.adjacency_list:
            self.adjacency_list[task.id] = set()
        for dep in task.dependencies:
            if dep not in self.adjacency_list:
                self.adjacency_list[dep] = set()
            self.adjacency_list[dep].add(task.id)
        logger.info(f"Added task '{task.name}' ({task.id}) to DAG graph.")

    def get_ready_tasks(self) -> List[Task]:
        ready = []
        for task in self.tasks.values():
            if task.status == TaskStatus.PENDING:
                deps_met = True
                for dep_id in task.dependencies:
                    dep_task = self.tasks.get(dep_id)
                    if not dep_task or dep_task.status != TaskStatus.COMPLETED:
                        deps_met = False
                        break
                if deps_met:
                    task.status = TaskStatus.READY
                    ready.append(task)
        return ready

    def resolve_execution_order(self) -> List[str]:
        in_degree = {n: 0 for n in self.tasks}
        for node in self.adjacency_list:
            for neighbor in self.adjacency_list[node]:
                if neighbor in in_degree:
                    in_degree[neighbor] += 1

        queue = [n for n in in_degree if in_degree[n] == 0]
        order = []
        while queue:
            node = queue.pop(0)
            order.append(node)
            for neighbor in self.adjacency_list.get(node, []):
                if neighbor in in_degree:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)
        if len(order) != len(self.tasks):
            raise ValueError("TaskGraph contains a circular dependency cycle!")
        return order
