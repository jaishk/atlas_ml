"""Tests for ConfigLoader."""

import json
import pytest
from atlasml.config.loader import ConfigLoader
from atlasml.core.exceptions import ConfigError, ConfigNotFoundError


def test_load_config_from_valid_string():
    raw_json = json.dumps({
        "recipe_id": "test_pipeline",
        "max_active_runs": 2,
        "params": {"lr": 0.01}
    })
    data = ConfigLoader.load_from_string(raw_json)
    assert data["recipe_id"] == "test_pipeline"
    assert data["max_active_runs"] == 2


def test_load_config_from_invalid_string():
    with pytest.raises(ConfigError, match="Invalid JSON string for configuration"):
        ConfigLoader.load_from_string("{malformed_json:")


def test_load_config_not_a_dict():
    with pytest.raises(ConfigError, match="Configuration root must be a JSON object"):
        ConfigLoader.load_from_string('"string_not_object"')


def test_load_config_from_file(tmp_path):
    conf_file = tmp_path / "config.json"
    conf_data = {"recipe_id": "file_pipe", "params": {"k": "v"}}
    conf_file.write_text(json.dumps(conf_data), encoding="utf-8")

    loaded = ConfigLoader.load_from_file(str(conf_file))
    assert loaded == conf_data


def test_load_config_not_found():
    with pytest.raises(ConfigNotFoundError, match="Config file not found"):
        ConfigLoader.load_from_file("non_existent_config_file.json")
