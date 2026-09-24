"""Tests for DAG topological sorting and waves."""

import pytest
from atlasml.dag.builder import DAGBuilder
from atlasml.recipe.schema import Recipe, StepDefinition


def test_topological_sort_complex_tree():
    #      ┌→ B ─→ D
    # A ───┤
    #      └→ C ─→ E
    recipe = Recipe(steps={
        "A": StepDefinition(name="A", task="pkg.A", upstream=[]),
        "B": StepDefinition(name="B", task="pkg.B", upstream=["A"]),
        "C": StepDefinition(name="C", task="pkg.C", upstream=["A"]),
        "D": StepDefinition(name="D", task="pkg.D", upstream=["B"]),
        "E": StepDefinition(name="E", task="pkg.E", upstream=["C"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=False)
    order = dag.topological_sort()

    # In any valid topological order:
    # A must come before B and C
    assert order.index("A") < order.index("B")
    assert order.index("A") < order.index("C")
    # B must come before D
    assert order.index("B") < order.index("D")
    # C must come before E
    assert order.index("C") < order.index("E")

    waves = dag.get_execution_waves()
    assert waves == [["A"], ["B", "C"], ["D", "E"]]


def test_roots_and_leaves():
    recipe = Recipe(steps={
        "root1": StepDefinition(name="root1", task="pkg.R1", upstream=[]),
        "root2": StepDefinition(name="root2", task="pkg.R2", upstream=[]),
        "join": StepDefinition(name="join", task="pkg.J", upstream=["root1", "root2"]),
        "leaf1": StepDefinition(name="leaf1", task="pkg.L1", upstream=["join"]),
        "leaf2": StepDefinition(name="leaf2", task="pkg.L2", upstream=["join"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=False)
    root_names = {r.name for r in dag.roots()}
    leaf_names = {l.name for l in dag.leaves()}

    assert root_names == {"root1", "root2"}
    assert leaf_names == {"leaf1", "leaf2"}
