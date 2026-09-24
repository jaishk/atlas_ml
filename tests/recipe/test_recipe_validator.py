"""Tests for RecipeValidator."""

import pytest
from atlasml.core.exceptions import RecipeValidationError
from atlasml.recipe.validator import RecipeValidator


def test_valid_recipe():
    valid_data = {
        "steps": {
            "step_a": {"task": "pkg.TaskA", "upstream": []},
            "step_b": {"task": "pkg.TaskB", "upstream": ["step_a"]},
        }
    }
    # Should not raise
    RecipeValidator.validate(valid_data)


def test_missing_steps_key():
    with pytest.raises(RecipeValidationError, match="Missing required top-level key: 'steps'"):
        RecipeValidator.validate({"not_steps": {}})


def test_empty_steps():
    with pytest.raises(RecipeValidationError, match="'steps' dictionary cannot be empty"):
        RecipeValidator.validate({"steps": {}})


def test_steps_not_a_dict():
    with pytest.raises(RecipeValidationError, match="'steps' must be a dictionary"):
        RecipeValidator.validate({"steps": ["step1", "step2"]})


def test_missing_task_field():
    with pytest.raises(RecipeValidationError, match="missing mandatory 'task' field"):
        RecipeValidator.validate({
            "steps": {
                "step_a": {"upstream": []}
            }
        })


def test_invalid_task_field_type():
    with pytest.raises(RecipeValidationError, match="'task' must be a non-empty Python dotted path"):
        RecipeValidator.validate({
            "steps": {
                "step_a": {"task": 123, "upstream": []}
            }
        })


def test_missing_upstream_field():
    with pytest.raises(RecipeValidationError, match="missing 'upstream' field"):
        RecipeValidator.validate({
            "steps": {
                "step_a": {"task": "pkg.TaskA"}
            }
        })


def test_invalid_upstream_type():
    with pytest.raises(RecipeValidationError, match="'upstream' must be a list"):
        RecipeValidator.validate({
            "steps": {
                "step_a": {"task": "pkg.TaskA", "upstream": "not_a_list"}
            }
        })


def test_disallowed_v1_fields():
    with pytest.raises(RecipeValidationError, match="contains fields not supported in Recipe V1"):
        RecipeValidator.validate({
            "steps": {
                "step_a": {
                    "task": "pkg.TaskA",
                    "upstream": [],
                    "env": "production",
                    "memory": "16GB"
                }
            }
        })
