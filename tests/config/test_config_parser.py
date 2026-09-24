"""Tests for Config and ConfigParser."""

import pytest
from atlasml.config.parser import Config, ConfigParser


def test_config_parser_full():
    raw_data = {
        "recipe_id": "Steel_Coil_Model",
        "max_active_runs": 4,
        "params": {
            "runtime_config": {
                "fetch_input_data": {"input_path": "/data/coils.csv"},
                "trainer": {"max_depth": 5}
            },
            "global_variables": {
                "item_id": "coil_id",
                "target": "defect_flag"
            },
            "Offline_Tables": {
                "raw_coils": "db.coils"
            }
        }
    }

    config = ConfigParser.parse(raw_data)
    assert isinstance(config, Config)
    assert config.recipe_id == "Steel_Coil_Model"
    assert config.max_active_runs == 4

    # Dict access
    assert config["recipe_id"] == "Steel_Coil_Model"
    assert config.get("recipe_id") == "Steel_Coil_Model"
    assert len(config) == 3

    # Properties
    assert config.global_variables["item_id"] == "coil_id"
    assert config.offline_tables["raw_coils"] == "db.coils"
    assert config.get_step_runtime_params("trainer") == {"max_depth": 5}
    assert config.get_step_runtime_params("non_existent_step") == {}


def test_config_parser_defaults():
    config = ConfigParser.parse({})
    assert config.recipe_id == "default_pipeline"
    assert config.max_active_runs == 1
    assert config.params == {}
    assert config.runtime_config == {}
    assert config.global_variables == {}
    assert config.offline_tables == {}
