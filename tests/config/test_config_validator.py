"""Tests for ConfigValidator."""

import pytest
from atlasml.config.validator import ConfigValidator
from atlasml.core.exceptions import ConfigValidationError


def test_valid_config():
    valid = {
        "recipe_id": "Diagnosis_Run",
        "max_active_runs": 5,
        "params": {
            "runtime_config": {
                "fetch_input_data": {"path": "data.csv"}
            },
            "global_variables": {
                "target": "Target"
            },
            "Offline_Tables": {}
        }
    }
    # Should not raise
    ConfigValidator.validate(valid)


def test_config_not_dict():
    with pytest.raises(ConfigValidationError, match="Configuration root must be a JSON object"):
        ConfigValidator.validate("not_a_dict")  # type: ignore


def test_config_invalid_recipe_id():
    with pytest.raises(ConfigValidationError, match="'recipe_id' must be a string"):
        ConfigValidator.validate({"recipe_id": 12345})


def test_config_invalid_max_active_runs():
    with pytest.raises(ConfigValidationError, match="'max_active_runs' must be a positive integer"):
        ConfigValidator.validate({"max_active_runs": -1})


def test_config_invalid_runtime_config_type():
    with pytest.raises(ConfigValidationError, match="'params.runtime_config' must be a dictionary"):
        ConfigValidator.validate({
            "params": {
                "runtime_config": "not_a_dict"
            }
        })


def test_config_invalid_global_variables_type():
    with pytest.raises(ConfigValidationError, match="'params.global_variables' must be a dictionary"):
        ConfigValidator.validate({
            "params": {
                "global_variables": ["not", "a", "dict"]
            }
        })
