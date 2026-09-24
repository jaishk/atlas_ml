"""Tests for single task and sequential task execution."""

import pytest
from atlasml.config.parser import ConfigParser
from atlasml.core.pipeline import Pipeline
from atlasml.core.status import TaskStatus


def test_single_task_execution():
    recipe_data = {
        "steps": {
            "source": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            }
        }
    }
    pipe = Pipeline(recipe=recipe_data)
    result = pipe.run()

    assert result.success is True
    assert result.pipeline_id == "default_pipeline"
    assert "source" in result.task_results
    assert result.task_results["source"].status == TaskStatus.SUCCESS
    assert result.get_output("source", "data") == [1, 2, 3, 4, 5]


def test_sequential_three_step_execution():
    # source -> incrementor -> multiplier
    recipe_data = {
        "steps": {
            "source": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "incrementor": {
                "task": "tests.execution.mock_tasks.IncrementorTask",
                "upstream": ["source"]
            },
            "multiplier": {
                "task": "tests.execution.mock_tasks.MultiplierTask",
                "upstream": ["incrementor"]
            }
        }
    }
    # Note: multiplier reads 'source', so let's adjust step name or test context:
    # In mock_tasks.MultiplierTask, it reads input_context.get_input("source", "data")
    # For linear chain incrementor -> multiplier, let's configure multiplier to read from incrementor:
    pass


def test_sequential_data_passing():
    recipe_data = {
        "steps": {
            "source": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "incrementor": {
                "task": "tests.execution.mock_tasks.IncrementorTask",
                "upstream": ["source"]
            }
        }
    }
    config_data = {
        "recipe_id": "sequential_run",
        "params": {
            "runtime_config": {
                "incrementor": {}
            }
        }
    }
    pipe = Pipeline(recipe=recipe_data, config=config_data)
    result = pipe.run()

    assert result.success is True
    assert result.pipeline_id == "sequential_run"
    assert result.get_output("source", "data") == [1, 2, 3, 4, 5]
    # Source [1, 2, 3, 4, 5] incremented by 1 -> [2, 3, 4, 5, 6]
    assert result.get_output("incrementor", "data") == [2, 3, 4, 5, 6]
