"""
Execution result models for tasks and pipelines.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from atlasml.core.status import TaskStatus


@dataclass
class TaskExecutionResult:
    """Detailed execution result for a single task step."""
    task_name: str
    task_class: str
    status: TaskStatus
    duration: float = 0.0
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    skip_reason: Optional[str] = None

    @property
    def is_success(self) -> bool:
        return self.status == TaskStatus.SUCCESS

    @property
    def is_failed(self) -> bool:
        return self.status == TaskStatus.FAILED

    @property
    def is_skipped(self) -> bool:
        return self.status == TaskStatus.SKIPPED


@dataclass
class PipelineRunResult:
    """Aggregate result of a complete pipeline execution."""
    pipeline_id: str
    success: bool
    duration: float
    task_results: Dict[str, TaskExecutionResult] = field(default_factory=dict)
    task_outputs: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def get_output(self, task_name: str, key: Optional[str] = None) -> Any:
        """Fetch output dictionary or specific key from a task."""
        out = self.task_outputs.get(task_name)
        if out is None:
            return None
        if key is None:
            return out
        if isinstance(out, dict):
            return out.get(key)
        return None

    def get_result(self, task_name: str) -> Optional[TaskExecutionResult]:
        """Fetch task execution metadata result."""
        return self.task_results.get(task_name)

    @property
    def failed_tasks(self) -> List[str]:
        return [name for name, r in self.task_results.items() if r.is_failed]

    @property
    def skipped_tasks(self) -> List[str]:
        return [name for name, r in self.task_results.items() if r.is_skipped]

    @property
    def successful_tasks(self) -> List[str]:
        return [name for name, r in self.task_results.items() if r.is_success]

    def summary(self) -> str:
        """Generate human-readable execution summary report."""
        lines = [
            "=" * 68,
            f" PIPELINE EXECUTION REPORT: '{self.pipeline_id}'",
            f" Overall Status: {'SUCCESS' if self.success else 'FAILED'} (Duration: {self.duration:.2f}s)",
            "=" * 68,
            f"{'Step Name':<24} | {'Status':<10} | {'Time (s)':<9} | Details",
            "-" * 68,
        ]

        for name, res in self.task_results.items():
            time_str = f"{res.duration:.2f}" if res.status == TaskStatus.SUCCESS else "-"
            detail = ""
            if res.is_failed and res.error:
                detail = f"Error: {res.error}"
            elif res.is_skipped and res.skip_reason:
                detail = f"Reason: {res.skip_reason}"
            lines.append(f"{name:<24} | {res.status.value:<10} | {time_str:<9} | {detail}")

        lines.append("=" * 68)
        return "\n".join(lines)
