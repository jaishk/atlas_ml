"""
Schema and structural validation for AtlasML recipes.
"""

from typing import Any, Dict, List
from atlasml.core.exceptions import RecipeValidationError


class RecipeValidator:
    """Validates structural correctness of recipe dictionaries."""

    DISALLOWED_V1_FIELDS = {"env", "stage", "memory", "cores"}

    @classmethod
    def validate(cls, data: Dict[str, Any]) -> None:
        """
        Validate raw recipe dictionary.

        Raises:
            RecipeValidationError: If data violates the V1 recipe schema.
        """
        errors: List[str] = []

        if not isinstance(data, dict):
            raise RecipeValidationError("Recipe root must be a JSON object/dictionary.")

        if "steps" not in data:
            errors.append("Missing required top-level key: 'steps'.")
            raise RecipeValidationError("Recipe validation failed.", errors=errors)

        steps = data["steps"]
        if not isinstance(steps, dict):
            errors.append(f"'steps' must be a dictionary of step definitions, got {type(steps).__name__}.")
            raise RecipeValidationError("Recipe validation failed.", errors=errors)

        if len(steps) == 0:
            errors.append("'steps' dictionary cannot be empty.")
            raise RecipeValidationError("Recipe validation failed.", errors=errors)

        for step_name, step_data in steps.items():
            if not isinstance(step_name, str) or not step_name.strip():
                errors.append(f"Invalid step name '{step_name}': Step names must be non-empty strings.")
                continue

            if not isinstance(step_data, dict):
                errors.append(
                    f"Step '{step_name}' definition must be a dictionary, got {type(step_data).__name__}."
                )
                continue

            # Check for disallowed V1 fields
            found_disallowed = set(step_data.keys()).intersection(cls.DISALLOWED_V1_FIELDS)
            if found_disallowed:
                errors.append(
                    f"Step '{step_name}' contains fields not supported in Recipe V1: {sorted(list(found_disallowed))}. "
                    "Fields like 'env', 'stage', 'memory', 'cores' are reserved for future versions."
                )

            # Check task field
            if "task" not in step_data:
                errors.append(f"Step '{step_name}' is missing mandatory 'task' field.")
            elif not isinstance(step_data["task"], str) or not step_data["task"].strip():
                errors.append(f"Step '{step_name}' 'task' must be a non-empty Python dotted path string.")

            # Check upstream field
            if "upstream" not in step_data:
                errors.append(f"Step '{step_name}' is missing 'upstream' field (must be a list, e.g. []).")
            elif not isinstance(step_data["upstream"], list):
                errors.append(f"Step '{step_name}' 'upstream' must be a list of step names.")
            else:
                for idx, upstream_item in enumerate(step_data["upstream"]):
                    if not isinstance(upstream_item, str) or not upstream_item.strip():
                        errors.append(
                            f"Step '{step_name}' upstream[{idx}] must be a non-empty string, got {upstream_item!r}."
                        )

        if errors:
            raise RecipeValidationError(
                f"Recipe validation failed with {len(errors)} error(s).",
                errors=errors
            )
