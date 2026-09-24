"""
Validator for AtlasML configuration specifications.
"""

from typing import Any, Dict, List
from atlasml.core.exceptions import ConfigValidationError


class ConfigValidator:
    """Validates structural correctness of configuration dictionaries."""

    @classmethod
    def validate(cls, data: Dict[str, Any]) -> None:
        """
        Validate configuration dictionary.

        Raises:
            ConfigValidationError: If configuration fails validation rules.
        """
        errors: List[str] = []

        if not isinstance(data, dict):
            raise ConfigValidationError("Configuration root must be a JSON object/dictionary.")

        if "recipe_id" in data and not isinstance(data["recipe_id"], str):
            errors.append(
                f"'recipe_id' must be a string, got {type(data['recipe_id']).__name__}."
            )

        for field_name in ["max_workers", "max_active_runs"]:
            if field_name in data:
                val = data[field_name]
                if not isinstance(val, int) or val <= 0:
                    errors.append(f"'{field_name}' must be a positive integer, got {val!r}.")

        if "params" in data:
            params = data["params"]
            if not isinstance(params, dict):
                errors.append(f"'params' must be a dictionary, got {type(params).__name__}.")
            else:
                if "runtime_config" in params and not isinstance(params["runtime_config"], dict):
                    errors.append(
                        f"'params.runtime_config' must be a dictionary, got {type(params['runtime_config']).__name__}."
                    )
                if "global_variables" in params and not isinstance(params["global_variables"], dict):
                    errors.append(
                        f"'params.global_variables' must be a dictionary, got {type(params['global_variables']).__name__}."
                    )
                offline_tables = params.get("Offline_Tables", params.get("offline_tables"))
                if offline_tables is not None and not isinstance(offline_tables, dict):
                    errors.append(
                        f"'params.Offline_Tables' must be a dictionary, got {type(offline_tables).__name__}."
                    )

        if errors:
            raise ConfigValidationError(
                f"Configuration validation failed with {len(errors)} error(s).",
                errors=errors
            )
