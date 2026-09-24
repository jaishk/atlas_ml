"""
DAG builder for constructing and automatically visualizing pipeline DAGs from recipes.
"""

from typing import Dict
from atlasml.recipe.schema import Recipe
from atlasml.dag.graph import DAG
from atlasml.dag.node import DAGNode
from atlasml.dag.validator import DAGValidator
from atlasml.visualization.visualizer import DAGVisualizer


class DAGBuilder:
    """Constructs, validates, and automatically visualizes DAG instances."""

    @classmethod
    def build(cls, recipe: Recipe, auto_display: bool = True) -> DAG:
        """
        Build and validate a DAG from a Recipe.

        CRITICAL REQUIREMENT: Whenever a valid DAG is successfully created,
        AtlasML MUST automatically generate and display the DAG flowchart.

        Args:
            recipe: Structured Recipe object.
            auto_display: If True (default), automatically displays the DAG flowchart.

        Returns:
            Validated DAG instance.

        Raises:
            EmptyDAGError: If recipe has no steps.
            MissingDependencyError: If a step references an unknown upstream task.
            CircularDependencyError: If a cycle exists.
        """
        nodes: Dict[str, DAGNode] = {}

        # 1. Create nodes
        for step_name, step_def in recipe.steps.items():
            nodes[step_name] = DAGNode(
                name=step_name,
                task_path=step_def.task,
                upstream=step_def.upstream,
            )

        # 2. Build downstream edge relationships
        for step_name, node in nodes.items():
            for upstream_name in node.upstream:
                if upstream_name in nodes:
                    nodes[upstream_name].add_downstream(step_name)

        dag = DAG(nodes=nodes)

        # 3. Validate DAG integrity (cycles, missing deps, empty)
        DAGValidator.validate(dag)

        # 4. Mandatory Automatic Flowchart Display
        if auto_display:
            DAGVisualizer.display(dag)

        return dag
