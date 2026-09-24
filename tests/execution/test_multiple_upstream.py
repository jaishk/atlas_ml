"""Tests for fan-in, fan-out, and multiple upstream output provenance."""

from typing import Any, Dict
import pytest
from atlasml.core.context import TaskContext
from atlasml.core.pipeline import Pipeline
from atlasml.core.task import BaseTask


class ProducerB(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        return {"model": "TrainedDecisionTreeModel(depth=3)"}


class ProducerC(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        return {"features": ["temp", "speed", "pressure"]}


class ConsumerD(BaseTask):
    """Fans in from ProducerB and ProducerC."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        # Assert input_context has both upstream outputs cleanly separated by task name
        assert "task_b" in input_context["task_inputs"]
        assert "task_c" in input_context["task_inputs"]

        # Access both outputs with provenance
        model = input_context.get_input("task_b", "model")
        features = input_context.get_input("task_c", "features")

        return {
            "prediction_plan": f"Model '{model}' will use features {features}"
        }


def test_multiple_upstream_provenance():
    recipe_data = {
        "steps": {
            "task_b": {
                "task": "tests.execution.test_multiple_upstream.ProducerB",
                "upstream": []
            },
            "task_c": {
                "task": "tests.execution.test_multiple_upstream.ProducerC",
                "upstream": []
            },
            "task_d": {
                "task": "tests.execution.test_multiple_upstream.ConsumerD",
                "upstream": ["task_b", "task_c"]
            }
        }
    }

    pipe = Pipeline(recipe=recipe_data)
    result = pipe.run(max_workers=2)

    assert result.success is True
    plan = result.get_output("task_d", "prediction_plan")
    assert "TrainedDecisionTreeModel(depth=3)" in plan
    assert "temp" in plan
    assert "speed" in plan
