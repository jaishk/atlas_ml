"""
BaseTask interface and contract validation.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Protocol, runtime_checkable

from atlasml.core.context import TaskContext


@runtime_checkable
class TaskProtocol(Protocol):
    """Structural protocol for AtlasML tasks allowing duck typing."""

    def execute(self, input_context: Any) -> Any:
        ...


class BaseTask(ABC):
    """
    Standard base class for AtlasML tasks.

    Custom tasks should inherit from BaseTask and implement `execute()`.
    """

    @abstractmethod
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        """
        Execute the task business logic.

        Args:
            input_context: TaskContext containing configs, runtime_params,
                           and task_inputs from upstream steps.

        Returns:
            Dictionary containing task output artifacts, models, or data.
        """
        pass

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}>"
