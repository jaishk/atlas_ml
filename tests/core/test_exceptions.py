"""Tests for AtlasML exception hierarchy."""

import pytest
from atlasml.core.exceptions import (
    AtlasMLError,
    RecipeError,
    RecipeNotFoundError,
    RecipeValidationError,
    ConfigError,
    ConfigNotFoundError,
    ConfigValidationError,
    DAGError,
    CircularDependencyError,
    MissingDependencyError,
    InvalidDAGError,
    EmptyDAGError,
    TaskError,
    TaskNotFoundError,
    TaskImportError,
    InvalidTaskContractError,
    TaskExecutionError,
    PipelineError,
    PipelineExecutionError,
)


def test_base_atlasml_error():
    err = AtlasMLError("Base error message", details="Extra context")
    assert str(err) == "Base error message\nDetails: Extra context"
    assert issubclass(RecipeError, AtlasMLError)
    assert issubclass(ConfigError, AtlasMLError)
    assert issubclass(DAGError, AtlasMLError)
    assert issubclass(TaskError, AtlasMLError)
    assert issubclass(PipelineError, AtlasMLError)


def test_recipe_exceptions():
    not_found = RecipeNotFoundError("path/to/recipe.json")
    assert "path/to/recipe.json" in str(not_found)
    assert not_found.path == "path/to/recipe.json"

    val_err = RecipeValidationError("Invalid recipe", errors=["Missing task", "Bad upstream"])
    assert "Missing task" in str(val_err)
    assert len(val_err.errors) == 2


def test_config_exceptions():
    not_found = ConfigNotFoundError("path/to/config.json")
    assert "path/to/config.json" in str(not_found)

    val_err = ConfigValidationError("Config invalid", errors=["Missing params"])
    assert "Missing params" in str(val_err)


def test_dag_exceptions():
    cycle = CircularDependencyError(["A", "B", "C", "A"])
    assert "A -> B -> C -> A" in str(cycle)
    assert cycle.cycle_path == ["A", "B", "C", "A"]

    missing = MissingDependencyError("train_task", "data_prep")
    assert "train_task" in str(missing)
    assert "data_prep" in str(missing)

    empty = EmptyDAGError()
    assert "Recipe contains no steps" in str(empty)


def test_task_exceptions():
    not_found = TaskNotFoundError("step_1", "pkg.tasks.MyTask")
    assert "step_1" in str(not_found)

    import_err = TaskImportError("pkg.tasks.Broken", "ModuleNotFoundError: No module named 'pkg'")
    assert "pkg.tasks.Broken" in str(import_err)
    assert "No module named 'pkg'" in str(import_err)

    contract_err = InvalidTaskContractError("pkg.tasks.NoExec", "Missing execute()")
    assert "Missing execute()" in str(contract_err)

    orig_exc = ValueError("Invalid weights")
    exec_err = TaskExecutionError("trainer", "DecisionTreeTrainer", orig_exc)
    assert "trainer" in str(exec_err)
    assert "Invalid weights" in str(exec_err)
    assert exec_err.original_exception is orig_exc


def test_pipeline_exceptions():
    pipe_err = PipelineExecutionError(failed_tasks=["task_b"], skipped_tasks=["task_c", "task_d"])
    assert "task_b" in str(pipe_err)
    assert "task_c" in str(pipe_err)
    assert pipe_err.failed_tasks == ["task_b"]
    assert pipe_err.skipped_tasks == ["task_c", "task_d"]
