"""
File loader for AtlasML configuration specifications.
"""

import json
import os
from typing import Any, Dict
from atlasml.core.exceptions import ConfigError, ConfigNotFoundError


class ConfigLoader:
    """Loads configuration data from JSON files or strings."""

    @staticmethod
    def load_from_file(file_path: str) -> Dict[str, Any]:
        """
        Load configuration data from a JSON file.

        Args:
            file_path: Path to the JSON configuration file.

        Returns:
            Parsed dictionary containing raw configuration.

        Raises:
            ConfigNotFoundError: If the file does not exist.
            ConfigError: If JSON decoding fails or root is not an object.
        """
        if not os.path.exists(file_path):
            raise ConfigNotFoundError(file_path)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigError(
                f"Failed to parse JSON config file '{file_path}': {e.msg} at line {e.lineno}, col {e.colno}"
            ) from e
        except Exception as e:
            raise ConfigError(f"Error reading config file '{file_path}': {str(e)}") from e

        if not isinstance(data, dict):
            raise ConfigError(
                f"Invalid config format in '{file_path}'. Root structure must be a JSON object, got {type(data).__name__}."
            )

        return data

    @staticmethod
    def load_from_string(json_str: str) -> Dict[str, Any]:
        """
        Load configuration data from a raw JSON string.

        Args:
            json_str: Raw JSON string.

        Returns:
            Parsed dictionary.
        """
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ConfigError(f"Invalid JSON string for configuration: {e.msg}") from e

        if not isinstance(data, dict):
            raise ConfigError(f"Configuration root must be a JSON object, got {type(data).__name__}.")

        return data
