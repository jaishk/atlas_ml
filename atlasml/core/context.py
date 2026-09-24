"""
Task execution context representation.

Provides access to global configuration, step runtime parameters,
and upstream task outputs with explicit provenance.
"""

from typing import Any, Dict, Iterator, Mapping, Optional


class TaskContext(Mapping[str, Any]):
    """
    Immutable-like contextual container passed to Task.execute().

    Supports both dictionary-like access (`context['configs']`, `context.get('task_inputs')`)
    and attribute access (`context.configs`, `context.runtime_params`, `context.task_inputs`).
    """

    def __init__(
        self,
        configs: Optional[Dict[str, Any]] = None,
        runtime_params: Optional[Dict[str, Any]] = None,
        task_inputs: Optional[Dict[str, Dict[str, Any]]] = None,
    ):
        self._configs: Dict[str, Any] = configs or {}
        self._runtime_params: Dict[str, Any] = runtime_params or {}
        self._task_inputs: Dict[str, Dict[str, Any]] = task_inputs or {}

    @property
    def configs(self) -> Dict[str, Any]:
        """Entire pipeline configuration dictionary."""
        return self._configs

    @property
    def runtime_params(self) -> Dict[str, Any]:
        """Step-specific runtime configuration parameters."""
        return self._runtime_params

    @property
    def task_inputs(self) -> Dict[str, Dict[str, Any]]:
        """Upstream task outputs keyed by upstream step name."""
        return self._task_inputs

    def get_input(
        self,
        upstream_task: str,
        key: Optional[str] = None,
        default: Any = None
    ) -> Any:
        """
        Convenience accessor for upstream task outputs.

        Args:
            upstream_task: The name of the upstream step.
            key: Optional specific output key inside that step's output dictionary.
                 If None, returns the entire output dictionary of that step.
            default: Default value if task or key is not found.

        Returns:
            The requested output value or default.
        """
        task_output = self._task_inputs.get(upstream_task)
        if task_output is None:
            return default
        if key is None:
            return task_output
        if isinstance(task_output, dict):
            return task_output.get(key, default)
        return default

    # Mapping interface for dictionary compatibility
    def __getitem__(self, key: str) -> Any:
        if key == "configs":
            return self._configs
        elif key == "runtime_params":
            return self._runtime_params
        elif key == "task_inputs":
            return self._task_inputs
        raise KeyError(f"Invalid TaskContext key: '{key}'. Must be 'configs', 'runtime_params', or 'task_inputs'.")

    def __iter__(self) -> Iterator[str]:
        yield from ("configs", "runtime_params", "task_inputs")

    def __len__(self) -> int:
        return 3

    def to_dict(self) -> Dict[str, Any]:
        """Convert context to standard dictionary representation."""
        return {
            "configs": self._configs,
            "runtime_params": self._runtime_params,
            "task_inputs": self._task_inputs,
        }

    def __repr__(self) -> str:
        return (
            f"TaskContext(configs_keys={list(self._configs.keys())}, "
            f"runtime_param_keys={list(self._runtime_params.keys())}, "
            f"upstream_tasks={list(self._task_inputs.keys())})"
        )
