"""Tests for ASCII/Unicode flowchart generator."""

import pytest
from atlasml.dag.builder import DAGBuilder
from atlasml.recipe.schema import Recipe, StepDefinition
from atlasml.visualization.ascii_flowchart import ASCIIFlowchartGenerator


def test_ascii_flowchart_fan_in_fan_out():
    # Fan out from A to B, C, D; Fan in from B, C, D to E
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=[]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
        "C": StepDefinition(name="C", task="pkg.C", upstream=["A"]),
        "D": StepDefinition(name="D", task="pkg.D", upstream=["A"]),
        "E": StepDefinition(name="E", task="pkg.E", upstream=["B", "C", "D"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=False)
    chart = ASCIIFlowchartGenerator.render(dag)

    assert "ATLASML PIPELINE DAG FLOWCHART" in chart
    assert "5 Tasks, 6 Dependencies" in chart
    assert "A" in chart
    assert "B" in chart
    assert "C" in chart
    assert "D" in chart
    assert "E" in chart
    assert "Parallel Execution Wave: 3 tasks" in chart
    assert "Task Dependency Matrix" in chart


def test_ascii_flowchart_empty():
    from atlasml.dag.graph import DAG
    empty_dag = DAG()
    assert ASCIIFlowchartGenerator.render(empty_dag) == "[Empty Pipeline DAG]"
