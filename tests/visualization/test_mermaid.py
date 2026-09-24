"""Tests for Mermaid generator."""

import pytest
from atlasml.dag.builder import DAGBuilder
from atlasml.recipe.schema import Recipe, StepDefinition
from atlasml.visualization.mermaid import MermaidGenerator


def test_mermaid_generation():
    recipe = Recipe(steps={
        "prep": StepDefinition(name="prep", task="pkg.Prep", upstream=[]),
        "train": StepDefinition(name="train", task="pkg.Train", upstream=["prep"]),
    })

    dag = DAGBuilder.build(recipe, auto_display=False)
    mermaid = MermaidGenerator.render(dag)

    assert "```mermaid" in mermaid
    assert "graph TD" in mermaid
    assert 'prep["prep"]' in mermaid
    assert 'train["train"]' in mermaid
    assert "prep --> train" in mermaid
