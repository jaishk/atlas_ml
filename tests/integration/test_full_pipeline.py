"""
Integration tests: Running the full steel defect detection pipeline.
"""

import os
import pytest
from atlasml.core.pipeline import Pipeline
from atlasml.core.status import TaskStatus


def test_steel_defect_detection_sequential(capsys):
    recipe_path = "examples/defect_detection/recipes/defect_detection_sequential.json"
    config_path = "examples/defect_detection/configs/plant_a_config.json"

    pipe = Pipeline.from_files(recipe_path=recipe_path, config_path=config_path)

    # Validate pipeline and check mandatory flowchart
    assert pipe.validate() is True
    captured = capsys.readouterr()
    assert "ATLASML PIPELINE DAG FLOWCHART" in captured.out
    assert "decision_tree_trainer" in captured.out

    # Execute
    result = pipe.run(max_workers=2)

    assert result.success is True
    assert result.pipeline_id == "Plant_A_Defect_Diagnosis"
    assert len(result.successful_tasks) == 11

    # Verify task artifacts
    eval_res = result.get_output("model_evaluator", "metrics")
    assert eval_res is not None
    assert eval_res["accuracy"] >= 0.70

    rules = result.get_output("rule_generator", "extracted_rules")
    assert len(rules) > 0
    assert "IF" in rules[0]

    shap_res = result.get_output("shap_explainer", "feature_attributions")
    assert shap_res is not None
    assert len(shap_res) > 0

    preds = result.get_output("defect_predictor", "scored_predictions")
    assert len(preds) > 0
    assert "defect_probability" in preds[0]


def test_steel_defect_detection_parallel_plant_b():
    recipe_path = "examples/defect_detection/recipes/defect_detection_parallel.json"
    config_path = "examples/defect_detection/configs/plant_b_config.json"

    # Reuse same recipe structure with Plant B config
    pipe = Pipeline.from_files(recipe_path=recipe_path, config_path=config_path)
    result = pipe.run(max_workers=4)

    assert result.success is True
    assert result.pipeline_id == "Plant_B_Defect_Diagnosis"
    assert len(result.successful_tasks) == 11
    assert result.failed_tasks == []
    assert result.skipped_tasks == []

    # Check plant b specific depth parameter applied
    trainer_depth = result.get_output("decision_tree_trainer", "max_depth")
    assert trainer_depth == 5

    # Check predictions generated
    total_scored = result.get_output("defect_predictor", "total_coils_scored")
    assert total_scored > 0
