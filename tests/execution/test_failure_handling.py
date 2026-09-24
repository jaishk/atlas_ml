"""Tests for failure handling, cascading skips, and multiple upstream failures."""

import pytest
from atlasml.core.pipeline import Pipeline
from atlasml.core.status import TaskStatus


def test_single_task_failure_and_cascade():
    # step_a -> step_b (fails) -> step_c (skipped) -> step_d (skipped)
    recipe_data = {
        "steps": {
            "step_a": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "step_b": {
                "task": "tests.execution.mock_tasks.FailingTask",
                "upstream": ["step_a"]
            },
            "step_c": {
                "task": "tests.execution.mock_tasks.IncrementorTask",
                "upstream": ["step_b"]
            },
            "step_d": {
                "task": "tests.execution.mock_tasks.IncrementorTask",
                "upstream": ["step_c"]
            }
        }
    }

    pipe = Pipeline(recipe=recipe_data)
    result = pipe.run()

    assert result.success is False
    assert result.task_results["step_a"].status == TaskStatus.SUCCESS
    assert result.task_results["step_b"].status == TaskStatus.FAILED
    assert "Planned task failure" in result.task_results["step_b"].error

    assert result.task_results["step_c"].status == TaskStatus.SKIPPED
    assert "failed" in result.task_results["step_c"].skip_reason

    assert result.task_results["step_d"].status == TaskStatus.SKIPPED
    assert "skipped" in result.task_results["step_d"].skip_reason

    assert result.failed_tasks == ["step_b"]
    assert sorted(result.skipped_tasks) == ["step_c", "step_d"]


def test_multiple_upstream_failure_behavior():
    # Case 12:
    # B (fails) ──┐
    #             ├──→ D (must be SKIPPED)
    # C (success) ┘
    recipe_data = {
        "steps": {
            "task_b": {
                "task": "tests.execution.mock_tasks.FailingTask",
                "upstream": []
            },
            "task_c": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "task_d": {
                "task": "tests.execution.mock_tasks.JoinTask",
                "upstream": ["task_b", "task_c"]
            }
        }
    }

    pipe = Pipeline(recipe=recipe_data)
    result = pipe.run(max_workers=2)

    assert result.success is False
    assert result.task_results["task_b"].status == TaskStatus.FAILED
    assert result.task_results["task_c"].status == TaskStatus.SUCCESS  # C succeeds independently!
    assert result.task_results["task_d"].status == TaskStatus.SKIPPED  # D is skipped because B failed
    assert "failed" in result.task_results["task_d"].skip_reason


def test_empty_output_handling():
    # Case 13: Task returns None, downstream handles it safely
    recipe_data = {
        "steps": {
            "empty_producer": {
                "task": "tests.execution.mock_tasks.EmptyOutputTask",
                "upstream": []
            },
            "consumer": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": ["empty_producer"]
            }
        }
    }

    pipe = Pipeline(recipe=recipe_data)
    result = pipe.run()

    assert result.success is True
    assert result.task_results["empty_producer"].status == TaskStatus.SUCCESS
    assert result.task_results["empty_producer"].output == {}
    assert result.task_results["consumer"].status == TaskStatus.SUCCESS
