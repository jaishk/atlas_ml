"""Tests for DAG cycle detection."""

import pytest
from atlasml.core.exceptions import CircularDependencyError
from atlasml.dag.builder import DAGBuilder
from atlasml.recipe.schema import Recipe, StepDefinition


def test_self_cycle():
    # A -> A
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=["A"]),
    })

    with pytest.raises(CircularDependencyError) as exc_info:
        DAGBuilder.build(recipe, auto_display=False)
    assert "A" in str(exc_info.value)


def test_two_node_cycle():
    # A -> B -> A
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=["B"]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
    })

    with pytest.raises(CircularDependencyError) as exc_info:
        DAGBuilder.build(recipe, auto_display=False)
    assert "A" in str(exc_info.value)
    assert "B" in str(exc_info.value)


def test_three_node_cycle():
    # A -> B -> C -> A
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=["C"]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
        "C": StepDefinition(name="C", task="pkg.C", upstream=["B"]),
    })

    with pytest.raises(CircularDependencyError) as exc_info:
        DAGBuilder.build(recipe, auto_display=False)
    assert "A" in str(exc_info.value)
    assert "B" in str(exc_info.value)
    assert "C" in str(exc_info.value)


def test_branch_with_cycle():
    # Root -> Branch1 -> Ok
    #      -> Branch2 -> CycleX -> CycleY -> CycleX
    recipe = Recipe(steps={
        "root": StepDefinition(name="root", task="pkg.R", upstream=[]),
        "branch1": StepDefinition(name="branch1", task="pkg.B1", upstream=["root"]),
        "branch2": StepDefinition(name="branch2", task="pkg.B2", upstream=["root"]),
        "cycle_x": StepDefinition(name="cycle_x", task="pkg.CX", upstream=["branch2", "cycle_y"]),
        "cycle_y": StepDefinition(name="cycle_y", task="pkg.CY", upstream=["cycle_x"]),
    })

    with pytest.raises(CircularDependencyError) as exc_info:
        DAGBuilder.build(recipe, auto_display=False)
    assert "cycle_x" in str(exc_info.value)
