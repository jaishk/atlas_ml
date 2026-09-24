"""
Graph node and edge representations for the AtlasML DAG.
"""

from typing import List, Optional


class DAGNode:
    """Represents a task node in the pipeline DAG."""

    def __init__(self, name: str, task_path: str, upstream: Optional[List[str]] = None):
        self.name: str = name
        self.task_path: str = task_path
        self.upstream: List[str] = list(upstream or [])
        self.downstream: List[str] = []

    def add_downstream(self, node_name: str) -> None:
        """Register a downstream dependent node."""
        if node_name not in self.downstream:
            self.downstream.append(node_name)

    @property
    def is_root(self) -> bool:
        """Root nodes have no upstream dependencies."""
        return len(self.upstream) == 0

    @property
    def is_leaf(self) -> bool:
        """Leaf nodes have no downstream dependencies."""
        return len(self.downstream) == 0

    def __repr__(self) -> str:
        return f"DAGNode(name='{self.name}', task='{self.task_path}', upstream={self.upstream}, downstream={self.downstream})"
