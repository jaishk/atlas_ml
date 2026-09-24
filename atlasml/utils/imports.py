"""
Dynamic class import and reflection utilities for AtlasML tasks.
"""

import importlib
import inspect
import os
import sys
from typing import Any, Type

from atlasml.core.exceptions import InvalidTaskContractError, TaskImportError
from atlasml.core.task import TaskProtocol


def import_task_class(dotted_path: str) -> Type[Any]:
    """
    Dynamically import a task class from a dotted path (e.g., 'my_module.tasks.MyTask').

    Args:
        dotted_path: Fully qualified module and class name.

    Returns:
        The imported class object.

    Raises:
        TaskImportError: If the module or class cannot be found/imported.
        InvalidTaskContractError: If the imported item is not a class or lacks execute().
    """
    if not dotted_path or not isinstance(dotted_path, str):
        raise TaskImportError(str(dotted_path), "Task path must be a non-empty string.")

    # Ensure current working directory is on sys.path for local package resolution
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)

    parts = dotted_path.strip().rsplit(".", 1)
    if len(parts) != 2:
        raise TaskImportError(
            dotted_path,
            f"Expected dotted path in format '<module>.<ClassName>', got '{dotted_path}'."
        )

    module_name, class_name = parts

    try:
        module = importlib.import_module(module_name)
    except Exception as e:
        raise TaskImportError(
            dotted_path,
            f"Could not import module '{module_name}': {type(e).__name__}: {str(e)}"
        ) from e

    try:
        task_cls = getattr(module, class_name)
    except AttributeError:
        raise TaskImportError(
            dotted_path,
            f"Module '{module_name}' has no class or attribute named '{class_name}'."
        )

    if not inspect.isclass(task_cls):
        raise InvalidTaskContractError(
            dotted_path,
            f"'{class_name}' is not a class (found type: {type(task_cls).__name__})."
        )

    # Validate execution contract
    execute_attr = getattr(task_cls, "execute", None)
    if not callable(execute_attr):
        raise InvalidTaskContractError(
            dotted_path,
            f"Class '{class_name}' does not implement the mandatory 'execute(self, input_context)' method."
        )

    return task_cls
