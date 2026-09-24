"""
Data models and parser for AtlasML pipeline configurations.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, Mapping, Optional


@dataclass
class Config(Mapping[str, Any]):
    """
    Structured representation of pipeline configuration.

    Supports both object attribute access and dictionary-like access.
    """
    raw_data: Dict[str, Any] = field(default_factory=dict)
    recipe_id: str = "default_pipeline"
    max_workers: int = 1
    max_active_runs: int = 1
    params: Dict[str, Any] = field(default_factory=dict)

    @property
    def runtime_config(self) -> Dict[str, Any]:
        """Step-specific runtime configuration dictionaries."""
        return self.params.get("runtime_config", {})

    @property
    def global_variables(self) -> Dict[str, Any]:
        """Global pipeline variables accessible to all tasks."""
        return self.params.get("global_variables", {})

    @property
    def offline_tables(self) -> Dict[str, Any]:
        """Offline table definitions or references."""
        # Support case-insensitive variations like Offline_Tables or offline_tables
        return self.params.get("offline_tables", self.params.get("Offline_Tables", {}))

    def get_step_runtime_params(self, step_name: str) -> Dict[str, Any]:
        """Retrieve runtime configuration specific to the given step name."""
        return self.runtime_config.get(step_name, {})

    # Mapping interface for dictionary compatibility
    def __getitem__(self, key: str) -> Any:
        return self.raw_data[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self.raw_data)

    def __len__(self) -> int:
        return len(self.raw_data)

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw_data.get(key, default)

    def to_dict(self) -> Dict[str, Any]:
        return dict(self.raw_data)


class ConfigParser:
    """Parses raw configuration dictionaries into Config objects."""

    @classmethod
    def parse(cls, data: Dict[str, Any]) -> Config:
        """
        Parse raw dictionary into a structured Config instance.

        Args:
            data: Raw configuration dictionary.

        Returns:
            Structured Config instance.
        """
        recipe_id = data.get("recipe_id", "default_pipeline")
        raw_workers = data.get("max_workers", data.get("max_active_runs", 1))
        workers = int(raw_workers) if isinstance(raw_workers, int) else 1
        params = data.get("params", {})

        return Config(
            raw_data=data,
            recipe_id=str(recipe_id),
            max_workers=workers,
            max_active_runs=workers,
            params=dict(params) if isinstance(params, dict) else {},
        )
