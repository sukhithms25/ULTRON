from typing import List, Dict, Set
from app.runtime.exceptions import DependencyException
from app.runtime.schemas import ServiceDescriptor

class DependencyGraph:
    """Represents a static DAG of runtime service dependencies."""

    def __init__(self, descriptors: List[ServiceDescriptor]):
        self.nodes: Set[str] = {desc.service_id for desc in descriptors}
        self.adj_list: Dict[str, List[str]] = {desc.service_id: list(desc.dependencies) for desc in descriptors}

        # Validate that all declared dependencies exist in the graph nodes
        for service_id, deps in self.adj_list.items():
            for dep in deps:
                if dep not in self.nodes:
                    raise DependencyException(
                        f"Unsatisfied dependency: Service '{service_id}' depends on non-existent service '{dep}'."
                    )


class TopologicalResolver:
    """Resolves topological execution orders and checks for circular dependencies."""

    @staticmethod
    def resolve(graph: DependencyGraph) -> List[str]:
        """
        Performs a topological sort on the dependency graph.
        Returns the list of service IDs in execution (startup) order.
        Raises DependencyException if a circular dependency is detected.
        """
        # Node coloring states for cycle detection
        # 0: WHITE (unvisited), 1: GRAY (visiting), 2: BLACK (visited)
        state: Dict[str, int] = {node: 0 for node in graph.nodes}
        order: List[str] = []

        def dfs(node: str) -> None:
            state[node] = 1  # Mark as visiting

            for neighbor in graph.adj_list.get(node, []):
                neighbor_state = state.get(neighbor, 0)
                if neighbor_state == 1:
                    raise DependencyException(
                        f"Circular dependency detected involving '{node}' and '{neighbor}'."
                    )
                elif neighbor_state == 0:
                    dfs(neighbor)

            state[node] = 2  # Mark as visited
            order.append(node)

        for node in graph.nodes:
            if state[node] == 0:
                dfs(node)

        # Topological order is computed (leaves first). This is the correct order to start them!
        return order
