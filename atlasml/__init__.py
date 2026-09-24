"""
AtlasML: A generic, reusable, domain-agnostic ML pipeline framework.

Built on the mental model:
Recipe + Config + Tasks + DAG + Context + Execution Engine
"""

from atlasml.core.status import TaskStatus
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask
from atlasml.core.pipeline import Pipeline
from atlasml.core.exceptions import (
    AtlasMLError,
    RecipeError,
    RecipeNotFoundError,
    RecipeValidationError,
    ConfigError,
    ConfigNotFoundError,
    ConfigValidationError,
    DAGError,
    CircularDependencyError,
    MissingDependencyError,
    InvalidDAGError,
    TaskError,
    TaskNotFoundError,
    TaskImportError,
    TaskExecutionError,
    PipelineError,
)

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "BaseTask",
    "TaskContext",
    "TaskStatus",
    "Pipeline",
    "AtlasMLError",
    "RecipeError",
    "RecipeNotFoundError",
    "RecipeValidationError",
    "ConfigError",
    "ConfigNotFoundError",
    "ConfigValidationError",
    "DAGError",
    "CircularDependencyError",
    "MissingDependencyError",
    "InvalidDAGError",
    "TaskError",
    "TaskNotFoundError",
    "TaskImportError",
    "TaskExecutionError",
    "PipelineError",
]
