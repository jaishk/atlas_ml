"""
Directed Acyclic Graph (DAG) data structure and topology operations.
"""

from collections import deque
from typing import Dict, List, Optional, Set
from atlasml.core.exceptions import CircularDependencyError, EmptyDAGError
from atlasml.dag.node import DAGNode


class DAG:
    """
    Represents the complete pipeline execution dependency graph.
    """

    def __init__(self, nodes: Optional[Dict[str, DAGNode]] = None):
        self.nodes: Dict[str, DAGNode] = nodes or {}

    def get_node(self, name: str) -> Optional[DAGNode]:
        """Fetch node by name."""
        return self.nodes.get(name)

    @property
    def node_count(self) -> int:
        return len(self.nodes)

    @property
    def edge_count(self) -> int:
        return sum(len(node.downstream) for node in self.nodes.values())

    def roots(self) -> List[DAGNode]:
        """Return all root nodes (in-degree == 0, no upstream dependencies)."""
        return [node for node in self.nodes.values() if node.is_root]

    def leaves(self) -> List[DAGNode]:
        """Return all leaf nodes (out-degree == 0, no downstream dependents)."""
        return [node for node in self.nodes.values() if node.is_leaf]

    def topological_sort(self) -> List[str]:
        """
        Compute a linear topological ordering of tasks using Kahn's algorithm.

        Returns:
            List of node names ordered such that each task appears before its dependents.

        Raises:
            EmptyDAGError: If the DAG has no nodes.
            CircularDependencyError: If a cycle is detected.
        """
        if not self.nodes:
            raise EmptyDAGError()

        # In-degree map based on upstream dependencies
        in_degrees: Dict[str, int] = {name: len(node.upstream) for name, node in self.nodes.items()}
        queue = deque([name for name, deg in in_degrees.items() if deg == 0])
        ordered: List[str] = []

        while queue:
            current = queue.popleft()
            ordered.append(current)

            for downstream_name in self.nodes[current].downstream:
                in_degrees[downstream_name] -= 1
                if in_degrees[downstream_name] == 0:
                    queue.append(downstream_name)

        if len(ordered) != len(self.nodes):
            cycle_nodes = [name for name, deg in in_degrees.items() if deg > 0]
            cycle_path = self._trace_cycle(cycle_nodes)
            raise CircularDependencyError(cycle_path)

        return ordered

    def get_execution_waves(self) -> List[List[str]]:
        """
        Group tasks into topological waves (layers) of independent tasks.
        All tasks within a wave can be executed concurrently in parallel.

        Returns:
            List of waves, where each wave is a list of node names.
        """
        if not self.nodes:
            raise EmptyDAGError()

        in_degrees: Dict[str, int] = {name: len(node.upstream) for name, node in self.nodes.items()}
        current_wave = [name for name, deg in in_degrees.items() if deg == 0]
        waves: List[List[str]] = []
        processed_count = 0

        while current_wave:
            # Sort wave deterministically by name for reproducibility
            current_wave.sort()
            waves.append(current_wave)
            processed_count += len(current_wave)

            next_wave: List[str] = []
            for node_name in current_wave:
                for downstream_name in self.nodes[node_name].downstream:
                    in_degrees[downstream_name] -= 1
                    if in_degrees[downstream_name] == 0:
                        next_wave.append(downstream_name)

            current_wave = next_wave

        if processed_count != len(self.nodes):
            cycle_nodes = [name for name, deg in in_degrees.items() if deg > 0]
            cycle_path = self._trace_cycle(cycle_nodes)
            raise CircularDependencyError(cycle_path)

        return waves

    def get_all_downstream(self, node_name: str) -> Set[str]:
        """Recursively retrieve all transitive downstream dependents of a node."""
        visited: Set[str] = set()
        queue = deque([node_name])
        while queue:
            curr = queue.popleft()
            node = self.nodes.get(curr)
            if not node:
                continue
            for downstream in node.downstream:
                if downstream not in visited:
                    visited.add(downstream)
                    queue.append(downstream)
        return visited

    def get_all_upstream(self, node_name: str) -> Set[str]:
        """Recursively retrieve all transitive upstream ancestors of a node."""
        visited: Set[str] = set()
        queue = deque([node_name])
        while queue:
            curr = queue.popleft()
            node = self.nodes.get(curr)
            if not node:
                continue
            for upstream in node.upstream:
                if upstream not in visited:
                    visited.add(upstream)
                    queue.append(upstream)
        return visited

    def _trace_cycle(self, candidate_nodes: List[str]) -> List[str]:
        """Trace an exact cycle path among candidate nodes for diagnostics."""
        visited: Dict[str, int] = {}  # 0: unvisited, 1: visiting, 2: visited
        parent: Dict[str, str] = {}
        cycle: List[str] = []

        def dfs(u: str) -> bool:
            visited[u] = 1
            node = self.nodes.get(u)
            if node:
                for v in node.downstream:
                    if v not in candidate_nodes:
                        continue
                    if visited.get(v, 0) == 1:
                        # Cycle found!
                        curr = u
                        cycle.append(v)
                        while curr != v:
                            cycle.append(curr)
                            curr = parent.get(curr, v)
                        cycle.append(v)
                        cycle.reverse()
                        return True
                    elif visited.get(v, 0) == 0:
                        parent[v] = u
                        if dfs(v):
                            return True
            visited[u] = 2
            return False

        for node_name in candidate_nodes:
            if visited.get(node_name, 0) == 0:
                if dfs(node_name):
                    return cycle

        return candidate_nodes + [candidate_nodes[0]]
