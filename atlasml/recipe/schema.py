"""
Data models and schema definitions for AtlasML recipes.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class StepDefinition:
    """Represents a single step definition in a recipe."""
    name: str
    task: str
    upstream: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task": self.task,
            "upstream": list(self.upstream),
        }


@dataclass
class Recipe:
    """Represents a parsed AtlasML recipe."""
    steps: Dict[str, StepDefinition] = field(default_factory=dict)
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @property
    def step_names(self) -> List[str]:
        return list(self.steps.keys())

    def get_step(self, step_name: str) -> Optional[StepDefinition]:
        return self.steps.get(step_name)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "steps": {
                name: step.to_dict() for name, step in self.steps.items()
            }
        }
