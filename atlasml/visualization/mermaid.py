"""
Mermaid.js diagram generator for AtlasML DAG graphs.
"""

from typing import List
from atlasml.dag.graph import DAG


class MermaidGenerator:
    """Generates standard Mermaid flowchart syntax from DAG."""

    @classmethod
    def render(cls, dag: DAG) -> str:
        """
        Convert DAG to Mermaid graph TD syntax.

        Args:
            dag: The DAG to render.

        Returns:
            Mermaid markdown string.
        """
        lines: List[str] = ["```mermaid", "graph TD"]

        # Define nodes with readable styling
        for name, node in dag.nodes.items():
            lines.append(f'    {name}["{name}"]')

        # Add edges
        has_edges = False
        for name, node in dag.nodes.items():
            for downstream in node.downstream:
                lines.append(f"    {name} --> {downstream}")
                has_edges = True

        # If disconnected single nodes with no edges, ensure they are still listed
        if not has_edges and dag.nodes:
            lines.append("    %% Single-node or disconnected graph")

        lines.append("```")
        return "\n".join(lines)
