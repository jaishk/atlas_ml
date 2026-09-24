"""Tests for the AtlasML CLI."""

import pytest
from atlasml.cli.main import main


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "AtlasML: Modular, Recipe-Driven Machine Learning Pipeline Framework" in captured.out

    # Also test empty args
    ret = main([])
    assert ret == 0


def test_cli_validate(capsys):
    recipe_path = "examples/defect_detection/recipes/defect_detection_parallel.json"
    config_path = "examples/defect_detection/configs/plant_a_config.json"

    ret = main(["validate", "--recipe", recipe_path, "--config", config_path])
    assert ret == 0
    captured = capsys.readouterr()
    assert "ATLASML PIPELINE DAG FLOWCHART" in captured.out
    assert "[OK] Pipeline recipe, configuration, and DAG are valid" in captured.out


def test_cli_visualize(capsys):
    recipe_path = "examples/defect_detection/recipes/defect_detection_sequential.json"

    ret = main(["visualize", "--recipe", recipe_path, "--mode", "mermaid"])
    assert ret == 0
    captured = capsys.readouterr()
    assert "```mermaid" in captured.out
    assert "graph TD" in captured.out


def test_cli_run(capsys):
    recipe_path = "examples/defect_detection/recipes/defect_detection_parallel.json"
    config_path = "examples/defect_detection/configs/plant_b_config.json"

    ret = main(["run", "--recipe", recipe_path, "--config", config_path, "--workers", "2"])
    assert ret == 0
    captured = capsys.readouterr()
    assert "PIPELINE EXECUTION REPORT: 'Plant_B_Defect_Diagnosis'" in captured.out
    assert "Overall Status: SUCCESS" in captured.out
