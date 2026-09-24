"""
Parser for transforming validated recipe data into typed Recipe domain objects.
"""

from typing import Any, Dict
from atlasml.recipe.schema import Recipe, StepDefinition
from atlasml.recipe.validator import RecipeValidator


class RecipeParser:
    """Parses raw recipe dictionaries into structured Recipe objects."""

    @classmethod
    def parse(cls, data: Dict[str, Any], validate: bool = True) -> Recipe:
        """
        Parse raw recipe data into a Recipe object.

        Args:
            data: Raw dictionary containing recipe specification.
            validate: Whether to run structural validation first (default: True).

        Returns:
            Structured Recipe instance.
        """
        if validate:
            RecipeValidator.validate(data)

        steps_dict: Dict[str, StepDefinition] = {}
        for step_name, step_data in data.get("steps", {}).items():
            step_def = StepDefinition(
                name=step_name,
                task=step_data["task"].strip(),
                upstream=[u.strip() for u in step_data.get("upstream", [])],
            )
            steps_dict[step_name] = step_def

        return Recipe(steps=steps_dict, raw_data=data)
