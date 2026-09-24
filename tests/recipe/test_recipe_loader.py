"""Tests for RecipeLoader."""

import json
import os
import pytest
from atlasml.core.exceptions import RecipeError, RecipeNotFoundError
from atlasml.recipe.loader import RecipeLoader


def test_load_recipe_from_valid_string():
    raw_json = json.dumps({
        "steps": {
            "task_a": {"task": "pkg.TaskA", "upstream": []}
        }
    })
    data = RecipeLoader.load_from_string(raw_json)
    assert "steps" in data
    assert "task_a" in data["steps"]


def test_load_recipe_from_invalid_string():
    with pytest.raises(RecipeError, match="Invalid JSON string for recipe"):
        RecipeLoader.load_from_string("{not: valid: json")


def test_load_recipe_not_a_dict():
    with pytest.raises(RecipeError, match="Recipe root must be a JSON object"):
        RecipeLoader.load_from_string("[\"not\", \"a\", \"dict\"]")


def test_load_recipe_from_file(tmp_path):
    recipe_file = tmp_path / "valid_recipe.json"
    recipe_data = {
        "steps": {
            "task_1": {"task": "my.Task1", "upstream": []}
        }
    }
    recipe_file.write_text(json.dumps(recipe_data), encoding="utf-8")

    loaded = RecipeLoader.load_from_file(str(recipe_file))
    assert loaded == recipe_data


def test_load_recipe_file_not_found():
    with pytest.raises(RecipeNotFoundError, match="Recipe file not found"):
        RecipeLoader.load_from_file("non_existent_recipe_file_xyz.json")


def test_load_recipe_file_malformed(tmp_path):
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{broken json", encoding="utf-8")

    with pytest.raises(RecipeError, match="Failed to parse JSON recipe file"):
        RecipeLoader.load_from_file(str(bad_file))
