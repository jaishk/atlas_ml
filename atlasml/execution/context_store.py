"""
Thread-safe synchronized in-memory output and state store for AtlasML execution.
"""

import threading
from typing import Any, Dict, List, Optional
from atlasml.core.status import TaskStatus
from atlasml.execution.result import TaskExecutionResult


class ExecutionContextStore:
    """Thread-safe state and artifact repository for an active pipeline run."""

    def __init__(self):
        self._lock = threading.RLock()
        self._status_map: Dict[str, TaskStatus] = {}
        self._output_map: Dict[str, Dict[str, Any]] = {}
        self._result_map: Dict[str, TaskExecutionResult] = {}

    def init_tasks(self, task_names: List[str]) -> None:
        """Initialize all task states to PENDING."""
        with self._lock:
            for name in task_names:
                self._status_map[name] = TaskStatus.PENDING

    def get_status(self, task_name: str) -> TaskStatus:
        with self._lock:
            return self._status_map.get(task_name, TaskStatus.PENDING)

    def set_status(self, task_name: str, status: TaskStatus) -> None:
        with self._lock:
            self._status_map[task_name] = status

    def store_output(self, task_name: str, output: Any) -> None:
        with self._lock:
            if isinstance(output, dict):
                self._output_map[task_name] = output
            elif output is None:
                self._output_map[task_name] = {}
            else:
                self._output_map[task_name] = {"result": output}

    def get_output(self, task_name: str) -> Dict[str, Any]:
        with self._lock:
            return self._output_map.get(task_name, {})

    def get_all_outputs(self) -> Dict[str, Dict[str, Any]]:
        with self._lock:
            return {k: dict(v) for k, v in self._output_map.items()}

    def record_result(self, result: TaskExecutionResult) -> None:
        with self._lock:
            self._result_map[result.task_name] = result
            self._status_map[result.task_name] = result.status
            if result.output is not None:
                self.store_output(result.task_name, result.output)

    def get_all_results(self) -> Dict[str, TaskExecutionResult]:
        with self._lock:
            return dict(self._result_map)

    def can_run(self, task_name: str, upstream_names: List[str]) -> bool:
        """
        Check if a task is ready to run.
        A task can run if its status is PENDING and ALL upstream tasks are SUCCESS.
        """
        with self._lock:
            if self._status_map.get(task_name) != TaskStatus.PENDING:
                return False
            for up in upstream_names:
                if self._status_map.get(up) != TaskStatus.SUCCESS:
                    return False
            return True

    def should_skip(self, task_name: str, upstream_names: List[str]) -> Optional[str]:
        """
        Check if a task should be skipped due to upstream failure or skip.

        Returns:
            Reason string if task must be skipped, None otherwise.
        """
        with self._lock:
            if self._status_map.get(task_name) != TaskStatus.PENDING:
                return None
            for up in upstream_names:
                up_status = self._status_map.get(up)
                if up_status == TaskStatus.FAILED:
                    return f"Upstream dependency '{up}' failed."
                if up_status == TaskStatus.SKIPPED:
                    return f"Upstream dependency '{up}' was skipped."
            return None

    def all_terminal(self, task_names: List[str]) -> bool:
        """Check if all tasks have reached a terminal state."""
        with self._lock:
            return all(self._status_map.get(name, TaskStatus.PENDING).is_terminal for name in task_names)
