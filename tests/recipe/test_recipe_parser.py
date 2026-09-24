"""Tests for RecipeParser."""

import pytest
from atlasml.recipe.parser import RecipeParser
from atlasml.recipe.schema import Recipe, StepDefinition


def test_parse_valid_recipe():
    raw_data = {
        "steps": {
            "data_prep": {
                "task": "my_module.DataPreparator",
                "upstream": []
            },
            "train": {
                "task": "my_module.Trainer",
                "upstream": ["data_prep"]
            }
        }
    }

    recipe = RecipeParser.parse(raw_data)
    assert isinstance(recipe, Recipe)
    assert len(recipe.steps) == 2
    assert recipe.step_names == ["data_prep", "train"]

    prep_step = recipe.get_step("data_prep")
    assert isinstance(prep_step, StepDefinition)
    assert prep_step.name == "data_prep"
    assert prep_step.task == "my_module.DataPreparator"
    assert prep_step.upstream == []

    train_step = recipe.get_step("train")
    assert train_step.upstream == ["data_prep"]
    assert recipe.to_dict() == raw_data
