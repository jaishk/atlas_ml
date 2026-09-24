"""Tests for DAGBuilder and automatic flowchart display."""

import pytest
from atlasml.core.exceptions import MissingDependencyError
from atlasml.dag.builder import DAGBuilder
from atlasml.recipe.schema import Recipe, StepDefinition


def test_build_linear_dag(capsys):
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=[]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
        "C": StepDefinition(name="C", task="pkg.C", upstream=["B"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=True)
    assert dag.node_count == 3
    assert dag.edge_count == 2
    assert dag.topological_sort() == ["A", "B", "C"]

    # Verify mandatory automatic flowchart display occurred
    captured = capsys.readouterr()
    assert "ATLASML PIPELINE DAG FLOWCHART" in captured.out
    assert "A" in captured.out
    assert "B" in captured.out
    assert "C" in captured.out
    assert "downstream: [B]" in captured.out
    assert "downstream: [C]" in captured.out


def test_build_diamond_dag(capsys):
    # A -> B, C -> D
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=[]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
        "C": StepDefinition(name="C", task="pkg.C", upstream=["A"]),
        "D": StepDefinition(name="D", task="pkg.D", upstream=["B", "C"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=True)
    assert dag.node_count == 4
    assert dag.edge_count == 4

    waves = dag.get_execution_waves()
    assert len(waves) == 3
    assert waves[0] == ["A"]
    assert waves[1] == ["B", "C"]
    assert waves[2] == ["D"]

    captured = capsys.readouterr()
    assert "Parallel Execution Wave: 2 tasks" in captured.out
    assert "D" in captured.out


def test_build_missing_dependency():
    recipe = Recipe(steps={
        "model": StepDefinition(name="model", task="pkg.Model", upstream=["does_not_exist"])
    })

    with pytest.raises(MissingDependencyError, match="Step 'model' declares upstream dependency 'does_not_exist'"):
        DAGBuilder.build(recipe, auto_display=False)
