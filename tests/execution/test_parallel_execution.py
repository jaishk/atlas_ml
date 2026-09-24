"""Tests for parallel execution and concurrency timing."""

import time
import pytest
from atlasml.core.pipeline import Pipeline
from atlasml.core.status import TaskStatus


def test_parallel_execution_timing():
    # Two slow tasks running in parallel
    # root -> slow_a (0.1s), slow_b (0.1s)
    recipe_data = {
        "steps": {
            "root": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "slow_a": {
                "task": "tests.execution.mock_tasks.SlowTask",
                "upstream": ["root"]
            },
            "slow_b": {
                "task": "tests.execution.mock_tasks.SlowTask",
                "upstream": ["root"]
            }
        }
    }
    config_data = {
        "recipe_id": "parallel_timing_test",
        "params": {
            "runtime_config": {
                "slow_a": {"sleep_sec": 0.1},
                "slow_b": {"sleep_sec": 0.1}
            }
        }
    }

    start = time.perf_counter()
    pipe = Pipeline(recipe=recipe_data, config=config_data)
    result = pipe.run(max_workers=2)
    elapsed = time.perf_counter() - start

    assert result.success is True
    assert result.task_results["slow_a"].status == TaskStatus.SUCCESS
    assert result.task_results["slow_b"].status == TaskStatus.SUCCESS
    # If ran sequentially, elapsed >= 0.2s. Parallel should be under 0.18s
    assert elapsed < 0.19


def test_parallel_execution_uses_config_max_workers():
    recipe_data = {
        "steps": {
            "root": {
                "task": "tests.execution.mock_tasks.SourceTask",
                "upstream": []
            },
            "slow_a": {
                "task": "tests.execution.mock_tasks.SlowTask",
                "upstream": ["root"]
            },
            "slow_b": {
                "task": "tests.execution.mock_tasks.SlowTask",
                "upstream": ["root"]
            }
        }
    }
    config_data = {
        "recipe_id": "config_workers_test",
        "max_workers": 2,
        "params": {
            "runtime_config": {
                "slow_a": {"sleep_sec": 0.1},
                "slow_b": {"sleep_sec": 0.1}
            }
        }
    }

    start = time.perf_counter()
    pipe = Pipeline(recipe=recipe_data, config=config_data)
    # run() with NO arguments automatically uses max_workers=2 from config_data
    result = pipe.run()
    elapsed = time.perf_counter() - start

    assert result.success is True
    assert elapsed < 0.19
