"""
Exception hierarchy for AtlasML.

All exceptions inherit from AtlasMLError for predictable catching.
"""

from typing import List, Optional


class AtlasMLError(Exception):
    """Base exception for all AtlasML errors."""
    def __init__(self, message: str, details: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.details = details

    def __str__(self) -> str:
        if self.details:
            return f"{self.message}\nDetails: {self.details}"
        return self.message


# Recipe Exceptions
class RecipeError(AtlasMLError):
    """Base exception for recipe-related errors."""
    pass


class RecipeNotFoundError(RecipeError):
    """Raised when a recipe file cannot be located."""
    def __init__(self, path: str):
        super().__init__(f"Recipe file not found at: '{path}'")
        self.path = path


class RecipeValidationError(RecipeError):
    """Raised when a recipe violates the structural schema."""
    def __init__(self, message: str, errors: Optional[List[str]] = None):
        details = "\n  - " + "\n  - ".join(errors) if errors else None
        super().__init__(message, details=details)
        self.errors = errors or []


# Config Exceptions
class ConfigError(AtlasMLError):
    """Base exception for configuration-related errors."""
    pass


class ConfigNotFoundError(ConfigError):
    """Raised when a config file cannot be located."""
    def __init__(self, path: str):
        super().__init__(f"Config file not found at: '{path}'")
        self.path = path


class ConfigValidationError(ConfigError):
    """Raised when configuration validation fails."""
    def __init__(self, message: str, errors: Optional[List[str]] = None):
        details = "\n  - " + "\n  - ".join(errors) if errors else None
        super().__init__(message, details=details)
        self.errors = errors or []


# DAG Exceptions
class DAGError(AtlasMLError):
    """Base exception for DAG graph and topology errors."""
    pass


class CircularDependencyError(DAGError):
    """Raised when a cycle is detected in the pipeline DAG."""
    def __init__(self, cycle_path: List[str]):
        cycle_str = " -> ".join(cycle_path)
        message = f"Circular dependency detected in pipeline DAG: {cycle_str}"
        super().__init__(message)
        self.cycle_path = cycle_path


class MissingDependencyError(DAGError):
    """Raised when a task declares an upstream dependency that does not exist."""
    def __init__(self, task_name: str, missing_upstream: str):
        message = (
            f"Step '{task_name}' declares upstream dependency '{missing_upstream}', "
            f"which does not exist in the recipe."
        )
        super().__init__(message)
        self.task_name = task_name
        self.missing_upstream = missing_upstream


class InvalidDAGError(DAGError):
    """Raised when the DAG structure is fundamentally invalid (e.g., empty)."""
    pass


class EmptyDAGError(InvalidDAGError):
    """Raised when a recipe defines zero tasks."""
    def __init__(self):
        super().__init__("Cannot construct DAG: Recipe contains no steps.")


# Task Exceptions
class TaskError(AtlasMLError):
    """Base exception for task lifecycle and reflection errors."""
    pass


class TaskNotFoundError(TaskError):
    """Raised when a step references an unresolvable task."""
    def __init__(self, step_name: str, task_path: str):
        super().__init__(f"Step '{step_name}' references task '{task_path}', which could not be found.")
        self.step_name = step_name
        self.task_path = task_path


class TaskImportError(TaskError):
    """Raised when dynamic import of a task class fails."""
    def __init__(self, task_path: str, reason: str):
        super().__init__(
            f"Failed to dynamically import task '{task_path}'.",
            details=reason
        )
        self.task_path = task_path
        self.reason = reason


class InvalidTaskContractError(TaskError):
    """Raised when a task class does not adhere to the BaseTask interface."""
    def __init__(self, task_path: str, reason: str):
        super().__init__(
            f"Task '{task_path}' violates AtlasML task contract: {reason}"
        )
        self.task_path = task_path


class TaskExecutionError(TaskError):
    """Raised when an unhandled exception occurs inside Task.execute()."""
    def __init__(self, step_name: str, task_class: str, original_exception: Exception):
        msg = f"Task '{step_name}' ({task_class}) failed during execution: {original_exception}"
        super().__init__(msg, details=str(original_exception))
        self.step_name = step_name
        self.task_class = task_class
        self.original_exception = original_exception


# Pipeline Exceptions
class PipelineError(AtlasMLError):
    """Base exception for pipeline orchestration failures."""
    pass


class PipelineExecutionError(PipelineError):
    """Raised when one or more tasks fail during pipeline execution."""
    def __init__(self, failed_tasks: List[str], skipped_tasks: List[str]):
        msg = (
            f"Pipeline execution finished with failures. "
            f"Failed tasks: {failed_tasks}, Skipped tasks: {skipped_tasks}"
        )
        super().__init__(msg)
        self.failed_tasks = failed_tasks
        self.skipped_tasks = skipped_tasks
