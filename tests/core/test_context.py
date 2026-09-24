"""Tests for TaskContext."""

import pytest
from atlasml.core.context import TaskContext


def test_task_context_defaults():
    ctx = TaskContext()
    assert ctx.configs == {}
    assert ctx.runtime_params == {}
    assert ctx.task_inputs == {}
    assert len(ctx) == 3


def test_task_context_initialization():
    configs = {"recipe_id": "test_run", "max_active_runs": 2}
    runtime_params = {"threshold": 0.85, "model_type": "decision_tree"}
    task_inputs = {
        "prep_task": {"clean_data": [1, 2, 3]},
        "feature_task": {"features": ["f1", "f2"]},
    }

    ctx = TaskContext(
        configs=configs,
        runtime_params=runtime_params,
        task_inputs=task_inputs,
    )

    assert ctx.configs == configs
    assert ctx.runtime_params == runtime_params
    assert ctx.task_inputs == task_inputs

    # Dict access
    assert ctx["configs"] == configs
    assert ctx["runtime_params"] == runtime_params
    assert ctx["task_inputs"] == task_inputs

    # Mapping methods
    assert ctx.get("configs") == configs
    assert list(ctx.keys()) == ["configs", "runtime_params", "task_inputs"]


def test_task_context_invalid_key():
    ctx = TaskContext()
    with pytest.raises(KeyError, match="Invalid TaskContext key: 'invalid_key'"):
        _ = ctx["invalid_key"]


def test_task_context_get_input_provenance():
    task_inputs = {
        "task_a": {"model": "model_artifact_A", "score": 0.95},
        "task_b": {"features": ["col1", "col2"]},
    }
    ctx = TaskContext(task_inputs=task_inputs)

    # Fetch entire task dictionary
    assert ctx.get_input("task_a") == {"model": "model_artifact_A", "score": 0.95}

    # Fetch specific key
    assert ctx.get_input("task_a", "model") == "model_artifact_A"
    assert ctx.get_input("task_a", "score") == 0.95
    assert ctx.get_input("task_b", "features") == ["col1", "col2"]

    # Fallbacks and missing keys
    assert ctx.get_input("non_existent_task") is None
    assert ctx.get_input("non_existent_task", default={}) == {}
    assert ctx.get_input("task_a", "non_existent_key") is None
    assert ctx.get_input("task_a", "non_existent_key", default=42) == 42


def test_task_context_to_dict_and_repr():
    ctx = TaskContext(
        configs={"k1": "v1"},
        runtime_params={"param": 10},
        task_inputs={"t1": {"res": 1}},
    )
    d = ctx.to_dict()
    assert d == {
        "configs": {"k1": "v1"},
        "runtime_params": {"param": 10},
        "task_inputs": {"t1": {"res": 1}},
    }
    repr_str = repr(ctx)
    assert "TaskContext" in repr_str
    assert "configs_keys=['k1']" in repr_str
