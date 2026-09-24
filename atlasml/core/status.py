"""
Execution and task status definitions for AtlasML.
"""

from enum import Enum


class TaskStatus(str, Enum):
    """Lifecycle states of a task in AtlasML."""
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"

    @property
    def is_terminal(self) -> bool:
        """Return True if the task has reached a terminal state."""
        return self in (TaskStatus.SUCCESS, TaskStatus.FAILED, TaskStatus.SKIPPED)

    @property
    def is_success(self) -> bool:
        """Return True if the task completed successfully."""
        return self == TaskStatus.SUCCESS

    @property
    def is_failed(self) -> bool:
        """Return True if the task failed."""
        return self == TaskStatus.FAILED

    @property
    def is_skipped(self) -> bool:
        """Return True if the task was skipped."""
        return self == TaskStatus.SKIPPED

    def __str__(self) -> str:
        return self.value
