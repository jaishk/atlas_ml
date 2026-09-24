"""
Console and terminal ASCII/Unicode flowchart generator for AtlasML DAGs.
"""

import sys
from typing import Dict, List, Set
from atlasml.dag.graph import DAG


class ASCIIFlowchartGenerator:
    """Generates clean, readable ASCII/Unicode flowcharts of DAG topology."""

    # Box-drawing characters with ASCII fallback
    UNICODE_CHARS = {
        "tl": "┌", "tr": "┐", "bl": "└", "br": "┘",
        "h": "─", "v": "│", "down_arrow": "▼",
        "t_down": "┬", "t_up": "┴", "cross": "┼",
        "branch_right": "├", "turn_right": "└",
        "arrow_right": "→", "arrow_left": "←",
    }

    ASCII_CHARS = {
        "tl": "+", "tr": "+", "bl": "+", "br": "+",
        "h": "-", "v": "|", "down_arrow": "v",
        "t_down": "+", "t_up": "+", "cross": "+",
        "branch_right": "+", "turn_right": "\\",
        "arrow_right": ">", "arrow_left": "<",
    }

    @classmethod
    def _get_chars(cls) -> Dict[str, str]:
        # Detect if stdout encoding supports utf-8
        try:
            encoding = getattr(sys.stdout, "encoding", "utf-8") or "utf-8"
            "┌─┐".encode(encoding)
            return cls.UNICODE_CHARS
        except Exception:
            return cls.ASCII_CHARS

    @classmethod
    def render(cls, dag: DAG) -> str:
        """
        Render the DAG into a structured text flowchart.

        Args:
            dag: DAG instance to visualize.

        Returns:
            Formatted multiline flowchart string.
        """
        if dag.node_count == 0:
            return "[Empty Pipeline DAG]"

        c = cls._get_chars()
        waves = dag.get_execution_waves()
        lines: List[str] = []

        lines.append("=" * 64)
        lines.append(f" ATLASML PIPELINE DAG FLOWCHART ({dag.node_count} Tasks, {dag.edge_count} Dependencies)")
        lines.append("=" * 64)

        for wave_idx, wave_nodes in enumerate(waves):
            wave_header = f"Layer {wave_idx + 1}"
            if len(wave_nodes) > 1:
                wave_header += f" [Parallel Execution Wave: {len(wave_nodes)} tasks]"
            lines.append(f"\n--- {wave_header} ---")

            for node_name in wave_nodes:
                node = dag.nodes[node_name]
                box_width = max(len(node_name) + 4, 24)
                inner_pad = box_width - 2

                # Render node box
                top_border = f"  {c['tl']}{c['h'] * inner_pad}{c['tr']}"
                content_line = f"  {c['v']} {node_name.center(inner_pad - 2)} {c['v']}"
                bottom_border = f"  {c['bl']}{c['h'] * inner_pad}{c['br']}"

                lines.append(top_border)
                lines.append(content_line)
                lines.append(bottom_border)

                # Show connections
                if node.downstream:
                    downstream_str = ", ".join(node.downstream)
                    lines.append(f"     {c['v']}")
                    lines.append(f"     {c['down_arrow']} downstream: [{downstream_str}]")
                else:
                    lines.append(f"     (Pipeline Output / Leaf)")

        # Detailed dependency matrix
        lines.append("\n" + "-" * 64)
        lines.append(" Task Dependency Matrix:")
        lines.append("-" * 64)
        for name in dag.topological_sort():
            node = dag.nodes[name]
            up = ", ".join(node.upstream) if node.upstream else "None (Root)"
            down = ", ".join(node.downstream) if node.downstream else "None (Leaf)"
            lines.append(f"  * {name:<22} | Upstream: {up:<18} | Downstream: {down}")
        lines.append("=" * 64 + "\n")

        return "\n".join(lines)
