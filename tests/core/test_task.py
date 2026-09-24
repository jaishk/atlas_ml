"""Tests for BaseTask and TaskProtocol."""

from typing import Any, Dict
import pytest
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask, TaskProtocol


class ConcreteTask(BaseTask):
    """Valid concrete implementation of BaseTask."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        val = input_context.runtime_params.get("multiplier", 2)
        return {"result": val * 10}


class DuckTypedTask:
    """Class that implements execute() without inheriting from BaseTask."""

    def execute(self, input_context: Any) -> Any:
        return {"duck": True}


class IncompleteTask(BaseTask):
    """Class failing to implement execute()."""
    pass


def test_base_task_contract_enforcement():
    with pytest.raises(TypeError, match="Can't instantiate abstract class IncompleteTask"):
        _ = IncompleteTask()  # type: ignore


def test_concrete_task_execution():
    task = ConcreteTask()
    assert repr(task) == "<ConcreteTask>"

    ctx = TaskContext(runtime_params={"multiplier": 5})
    output = task.execute(ctx)
    assert output == {"result": 50}


def test_task_protocol_duck_typing():
    assert isinstance(ConcreteTask(), TaskProtocol)
    assert isinstance(DuckTypedTask(), TaskProtocol)

    class NotATask:
        pass

    assert not isinstance(NotATask(), TaskProtocol)
