"""
Structural and semantic validation for AtlasML DAG graphs.
"""

from atlasml.core.exceptions import (
    CircularDependencyError,
    EmptyDAGError,
    MissingDependencyError,
)
from atlasml.dag.graph import DAG


class DAGValidator:
    """Validates structural and semantic properties of the DAG."""

    @classmethod
    def validate(cls, dag: DAG) -> None:
        """
        Validate DAG integrity.

        Raises:
            EmptyDAGError: If DAG has no nodes.
            MissingDependencyError: If a node references an undeclared upstream task.
            CircularDependencyError: If a cycle is present in the graph.
        """
        if dag.node_count == 0:
            raise EmptyDAGError()

        # Check for missing upstream dependencies
        for node_name, node in dag.nodes.items():
            for upstream_name in node.upstream:
                if upstream_name not in dag.nodes:
                    raise MissingDependencyError(
                        task_name=node_name,
                        missing_upstream=upstream_name
                    )

        # Validate acyclicity by computing topological sort
        dag.topological_sort()
