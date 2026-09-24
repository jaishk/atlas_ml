"""
Unified DAG Visualizer dispatcher for AtlasML.
"""

import sys
from typing import Optional, TextIO
from atlasml.dag.graph import DAG
from atlasml.visualization.ascii_flowchart import ASCIIFlowchartGenerator
from atlasml.visualization.mermaid import MermaidGenerator


class DAGVisualizer:
    """Dispatches DAG visualization to console and notebook environments."""

    @classmethod
    def to_ascii(cls, dag: DAG) -> str:
        """Generate text/ASCII flowchart."""
        return ASCIIFlowchartGenerator.render(dag)

    @classmethod
    def to_mermaid(cls, dag: DAG) -> str:
        """Generate Mermaid diagram code."""
        return MermaidGenerator.render(dag)

    @classmethod
    def display(cls, dag: DAG, file: Optional[TextIO] = None) -> str:
        """
        Display the DAG flowchart immediately.

        Outputs the ASCII diagram to the stream (default: sys.stdout).
        If running inside an interactive Jupyter notebook session, also
        renders the rich Mermaid/HTML representation.

        Returns:
            The rendered ASCII flowchart string.
        """
        out_stream = file or sys.stdout
        ascii_chart = cls.to_ascii(dag)
        print(ascii_chart, file=out_stream)

        # Check for active Jupyter / IPython environment
        cls._try_jupyter_display(dag)

        return ascii_chart

    @classmethod
    def _try_jupyter_display(cls, dag: DAG) -> None:
        """Attempt to render rich output if inside a Jupyter kernel."""
        try:
            from IPython import get_ipython  # type: ignore
            ip = get_ipython()
            if ip is not None:
                from IPython.display import Markdown, display  # type: ignore
                mermaid_code = cls.to_mermaid(dag)
                display(Markdown(mermaid_code))
        except Exception:
            # Silently fall back to standard text output if IPython/display is unavailable
            pass
