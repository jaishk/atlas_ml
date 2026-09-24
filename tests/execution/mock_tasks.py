"""
Mock task definitions used for testing execution flows.
"""

import time
from typing import Any, Dict
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class SourceTask(BaseTask):
    """Produces initial data."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        return {"data": [1, 2, 3, 4, 5]}


class IncrementorTask(BaseTask):
    """Reads data from 'source' and adds 1."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        source_data = input_context.get_input("source", "data", [])
        return {"data": [x + 1 for x in source_data]}


class MultiplierTask(BaseTask):
    """Reads data from 'source' and multiplies by param."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        source_data = input_context.get_input("source", "data", [])
        mult = input_context.runtime_params.get("factor", 2)
        return {"data": [x * mult for x in source_data]}


class JoinTask(BaseTask):
    """Fans in from two upstream tasks and aggregates."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        data1 = input_context.get_input("branch1", "data", [])
        data2 = input_context.get_input("branch2", "data", [])
        return {"combined": data1 + data2}


class SlowTask(BaseTask):
    """Sleeps for duration to test parallel timing."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        sleep_sec = input_context.runtime_params.get("sleep_sec", 0.1)
        time.sleep(sleep_sec)
        return {"slept": sleep_sec}


class FailingTask(BaseTask):
    """Intentionally raises an exception."""
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        msg = input_context.runtime_params.get("error_msg", "Planned task failure")
        raise RuntimeError(msg)


class EmptyOutputTask(BaseTask):
    """Returns None or empty dictionary."""
    def execute(self, input_context: TaskContext) -> Any:
        return None
