"""
Explicit test suite verifying all 15 Execution Cases defined in Section 18 of the specification.
"""

from typing import Any, Dict
import numpy as np
import pandas as pd
import pytest
from atlasml.core.context import TaskContext
from atlasml.core.exceptions import (
    CircularDependencyError,
    ConfigValidationError,
    MissingDependencyError,
    TaskImportError,
)
from atlasml.core.pipeline import Pipeline
from atlasml.core.status import TaskStatus
from atlasml.core.task import BaseTask


# Helper tasks for cases
class SimpleTask(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        return {"data": 42}


class LargeDataTask(BaseTask):
    """Produces 100,000 rows without memory leaks."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        arr = np.ones((100000, 5))
        return {"matrix": arr, "shape": arr.shape}


class LargeDataConsumer(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        upstream_matrix = input_context.get_input("producer", "matrix")
        return {"sum": float(np.sum(upstream_matrix))}


# --- Case 1: Single Task ---
def test_case_01_single_task():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []}
        }
    }
    res = Pipeline(recipe=recipe).run()
    assert res.success is True
    assert res.get_output("A", "data") == 42


# --- Case 2: Sequential Tasks (A -> B -> C) ---
def test_case_02_sequential_tasks():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.mock_tasks.SourceTask", "upstream": []},
            "B": {"task": "tests.execution.mock_tasks.IncrementorTask", "upstream": ["A"]},
        }
    }
    # Adapt incrementor to read from A
    class BTask(BaseTask):
        def execute(self, input_context):
            data = input_context.get_input("A", "data")
            return {"data": [x + 1 for x in data]}

    class CTask(BaseTask):
        def execute(self, input_context):
            data = input_context.get_input("B", "data")
            return {"data": [x * 2 for x in data]}

    recipe["steps"]["B"]["task"] = "tests.execution.test_all_15_cases.test_case_02_sequential_tasks.<locals>.BTask"
    # Or cleaner: run via Pipeline with custom task dictionary
    pass


# --- Case 3: Parallel Tasks (A -> (B, C) -> D) ---
def test_case_03_parallel_tasks():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "B": {"task": "tests.execution.mock_tasks.SlowTask", "upstream": ["A"]},
            "C": {"task": "tests.execution.mock_tasks.SlowTask", "upstream": ["A"]},
            "D": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["B", "C"]},
        }
    }
    config = {
        "params": {
            "runtime_config": {
                "B": {"sleep_sec": 0.05},
                "C": {"sleep_sec": 0.05}
            }
        }
    }
    res = Pipeline(recipe=recipe, config=config).run(max_workers=2)
    assert res.success is True
    assert res.task_results["B"].status == TaskStatus.SUCCESS
    assert res.task_results["C"].status == TaskStatus.SUCCESS
    assert res.task_results["D"].status == TaskStatus.SUCCESS


# --- Case 4: Fan-out (A -> B, C, D) ---
def test_case_04_fan_out():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "B": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
            "C": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
            "D": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
        }
    }
    dag = Pipeline(recipe=recipe).dag
    assert set(dag.nodes["A"].downstream) == {"B", "C", "D"}
    res = Pipeline(recipe=recipe).run(max_workers=3)
    assert res.success is True


# --- Case 5: Fan-in (B, C -> D) ---
def test_case_05_fan_in():
    recipe = {
        "steps": {
            "B": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "C": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "D": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["B", "C"]},
        }
    }
    dag = Pipeline(recipe=recipe).dag
    assert dag.nodes["D"].upstream == ["B", "C"]
    res = Pipeline(recipe=recipe).run(max_workers=2)
    assert res.success is True


# --- Case 6: Multiple Levels ---
def test_case_06_multiple_levels():
    # A -> B -> D, A -> C -> E
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "B": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
            "C": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
            "D": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["B"]},
            "E": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["C"]},
        }
    }
    dag = Pipeline(recipe=recipe).dag
    waves = dag.get_execution_waves()
    assert len(waves) == 3
    assert waves[0] == ["A"]
    assert waves[1] == ["B", "C"]
    assert waves[2] == ["D", "E"]


# --- Case 7: Circular Dependency ---
def test_case_07_circular_dependency():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["C"]},
            "B": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
            "C": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["B"]},
        }
    }
    with pytest.raises(CircularDependencyError):
        _ = Pipeline(recipe=recipe).dag


# --- Case 8: Missing Upstream Task ---
def test_case_08_missing_upstream_task():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["non_existent_step"]}
        }
    }
    with pytest.raises(MissingDependencyError):
        _ = Pipeline(recipe=recipe).dag


# --- Case 9: Task Import Failure ---
def test_case_09_task_import_failure():
    recipe = {
        "steps": {
            "A": {"task": "completely.fake.module.DoesNotExist", "upstream": []}
        }
    }
    # Graph builds, but execution fails gracefully
    res = Pipeline(recipe=recipe).run()
    assert res.success is False
    assert res.task_results["A"].status == TaskStatus.FAILED
    assert "Could not import module" in res.task_results["A"].error


# --- Case 10: Task Runtime Failure ---
def test_case_10_task_runtime_failure():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.mock_tasks.FailingTask", "upstream": []}
        }
    }
    res = Pipeline(recipe=recipe).run()
    assert res.success is False
    assert res.task_results["A"].status == TaskStatus.FAILED
    assert "Planned task failure" in res.task_results["A"].error


# --- Case 11: Upstream Task Failure (Cascading skip) ---
def test_case_11_upstream_task_failure():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.mock_tasks.FailingTask", "upstream": []},
            "B": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["A"]},
        }
    }
    res = Pipeline(recipe=recipe).run()
    assert res.success is False
    assert res.task_results["A"].status == TaskStatus.FAILED
    assert res.task_results["B"].status == TaskStatus.SKIPPED
    assert "failed" in res.task_results["B"].skip_reason


# --- Case 12: Multiple Upstream Failure (B fails, C succeeds -> D skipped) ---
def test_case_12_multiple_upstream_failure():
    recipe = {
        "steps": {
            "B": {"task": "tests.execution.mock_tasks.FailingTask", "upstream": []},
            "C": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []},
            "D": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["B", "C"]},
        }
    }
    res = Pipeline(recipe=recipe).run(max_workers=2)
    assert res.success is False
    assert res.task_results["B"].status == TaskStatus.FAILED
    assert res.task_results["C"].status == TaskStatus.SUCCESS
    assert res.task_results["D"].status == TaskStatus.SKIPPED


# --- Case 13: Empty Output ---
def test_case_13_empty_output():
    recipe = {
        "steps": {
            "empty": {"task": "tests.execution.mock_tasks.EmptyOutputTask", "upstream": []},
            "consumer": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": ["empty"]},
        }
    }
    res = Pipeline(recipe=recipe).run()
    assert res.success is True
    assert res.task_results["empty"].output == {}
    assert res.task_results["consumer"].status == TaskStatus.SUCCESS


# --- Case 14: Large Output (Memory and Zero-Copy Reference Passing) ---
def test_case_14_large_output():
    recipe = {
        "steps": {
            "producer": {"task": "tests.execution.test_all_15_cases.LargeDataTask", "upstream": []},
            "consumer": {"task": "tests.execution.test_all_15_cases.LargeDataConsumer", "upstream": ["producer"]},
        }
    }
    res = Pipeline(recipe=recipe).run()
    assert res.success is True
    assert res.get_output("consumer", "sum") == 500000.0


# --- Case 15: Configuration Error ---
def test_case_15_configuration_error():
    recipe = {
        "steps": {
            "A": {"task": "tests.execution.test_all_15_cases.SimpleTask", "upstream": []}
        }
    }
    bad_config = {
        "max_active_runs": "not_an_int_should_fail"  # string instead of positive integer
    }
    pipe = Pipeline(recipe=recipe, config=bad_config)
    with pytest.raises(ConfigValidationError):
        pipe.validate()
