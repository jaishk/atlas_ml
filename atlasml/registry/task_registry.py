"""
Task registry for resolving and caching dynamic task class imports.
"""

from typing import Any, Dict, Type
from atlasml.core.task import BaseTask
from atlasml.utils.imports import import_task_class


class TaskRegistry:
    """Resolves dotted task paths into instantiated task objects with caching."""

    def __init__(self):
        self._class_cache: Dict[str, Type[Any]] = {}

    def get_task_class(self, task_path: str) -> Type[Any]:
        """
        Retrieve task class from cache or dynamically import it.

        Args:
            task_path: Dotted module path to the task class.

        Returns:
            The imported class object.
        """
        if task_path not in self._class_cache:
            self._class_cache[task_path] = import_task_class(task_path)
        return self._class_cache[task_path]

    def create_task_instance(self, task_path: str) -> Any:
        """
        Instantiate a task from its dotted path.

        Args:
            task_path: Dotted module path to the task class.

        Returns:
            Instantiated task object.
        """
        task_cls = self.get_task_class(task_path)
        return task_cls()


# Global default registry
default_registry = TaskRegistry()
