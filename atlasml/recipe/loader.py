"""
File loader for AtlasML recipe specifications.
"""

import json
import os
from typing import Any, Dict
from atlasml.core.exceptions import RecipeError, RecipeNotFoundError


class RecipeLoader:
    """Loads raw recipe data from JSON files or strings."""

    @staticmethod
    def load_from_file(file_path: str) -> Dict[str, Any]:
        """
        Load recipe data from a JSON file.

        Args:
            file_path: Path to the JSON recipe file.

        Returns:
            Parsed dictionary containing raw recipe specification.

        Raises:
            RecipeNotFoundError: If the file does not exist.
            RecipeError: If the file is not valid JSON.
        """
        if not os.path.exists(file_path):
            raise RecipeNotFoundError(file_path)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise RecipeError(
                f"Failed to parse JSON recipe file '{file_path}': {e.msg} at line {e.lineno}, col {e.colno}"
            ) from e
        except Exception as e:
            raise RecipeError(f"Error reading recipe file '{file_path}': {str(e)}") from e

        if not isinstance(data, dict):
            raise RecipeError(
                f"Invalid recipe format in '{file_path}'. Root structure must be a JSON object, got {type(data).__name__}."
            )

        return data

    @staticmethod
    def load_from_string(json_str: str) -> Dict[str, Any]:
        """
        Load recipe data from a raw JSON string.

        Args:
            json_str: Raw JSON string.

        Returns:
            Parsed dictionary.
        """
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise RecipeError(f"Invalid JSON string for recipe: {e.msg}") from e

        if not isinstance(data, dict):
            raise RecipeError(f"Recipe root must be a JSON object, got {type(data).__name__}.")

        return data
