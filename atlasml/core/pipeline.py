"""
High-level Pipeline orchestrator facade for AtlasML.
"""

from typing import Any, Dict, Optional, Union
from atlasml.config.loader import ConfigLoader
from atlasml.config.parser import Config, ConfigParser
from atlasml.config.validator import ConfigValidator
from atlasml.dag.builder import DAGBuilder
from atlasml.dag.graph import DAG
from atlasml.execution.local import LocalExecutor
from atlasml.execution.result import PipelineRunResult
from atlasml.recipe.loader import RecipeLoader
from atlasml.recipe.parser import Recipe, RecipeParser
from atlasml.recipe.validator import RecipeValidator
from atlasml.visualization.visualizer import DAGVisualizer


class Pipeline:
    """
    Main entry point for defining, validating, visualizing, and executing
    AtlasML pipelines.
    """

    def __init__(
        self,
        recipe: Union[Recipe, Dict[str, Any], str],
        config: Optional[Union[Config, Dict[str, Any], str]] = None,
    ):
        # Ingest Recipe
        if isinstance(recipe, Recipe):
            self.recipe = recipe
        elif isinstance(recipe, str):
            raw_recipe = RecipeLoader.load_from_file(recipe)
            self.recipe = RecipeParser.parse(raw_recipe)
        elif isinstance(recipe, dict):
            self.recipe = RecipeParser.parse(recipe)
        else:
            raise TypeError(f"Invalid recipe type: {type(recipe).__name__}")

        # Ingest Config
        if config is None:
            self.config = Config()
        elif isinstance(config, Config):
            self.config = config
        elif isinstance(config, str):
            raw_config = ConfigLoader.load_from_file(config)
            self.config = ConfigParser.parse(raw_config)
        elif isinstance(config, dict):
            self.config = ConfigParser.parse(config)
        else:
            raise TypeError(f"Invalid config type: {type(config).__name__}")

        self._dag: Optional[DAG] = None

    @classmethod
    def from_files(cls, recipe_path: str, config_path: str) -> "Pipeline":
        """Instantiate pipeline directly from recipe and config file paths."""
        return cls(recipe=recipe_path, config=config_path)

    @property
    def dag(self) -> DAG:
        """Lazily build and validate DAG if not already built."""
        if self._dag is None:
            self._dag = DAGBuilder.build(self.recipe, auto_display=True)
        return self._dag

    def validate(self) -> bool:
        """
        Validate Recipe, Config, and DAG.
        CRITICAL: Always displays the DAG flowchart upon success.

        Returns:
            True if all components pass validation.
        """
        # Validate recipe
        RecipeValidator.validate(self.recipe.to_dict())

        # Validate config
        ConfigValidator.validate(self.config.to_dict())

        # Build & validate DAG (this automatically displays the flowchart!)
        _ = self.dag

        return True

    def visualize(self, mode: str = "terminal") -> str:
        """
        Generate DAG flowchart.

        Args:
            mode: 'terminal' (ASCII/Unicode) or 'mermaid'.

        Returns:
            Rendered diagram string.
        """
        if mode == "mermaid":
            return DAGVisualizer.to_mermaid(self.dag)
        return DAGVisualizer.to_ascii(self.dag)

    def run(self, max_workers: Optional[int] = None) -> PipelineRunResult:
        """
        Execute the pipeline locally with dependency-aware parallel scheduling.

        Args:
            max_workers: Concurrency limit for parallel tasks. If None, reads
                         from the configuration file ('max_workers' or 'max_active_runs'),
                         falling back to 4 if unspecified.

        Returns:
            PipelineRunResult detailing execution metrics and task outputs.
        """
        # Ensure DAG is built and flowchart displayed before execution
        active_dag = self.dag

        # Determine effective workers:
        # Priority: explicit argument > config.max_workers / config.max_active_runs > default 4
        if max_workers is not None:
            effective_workers = max_workers
        else:
            config_workers = getattr(self.config, "max_workers", None) or getattr(self.config, "max_active_runs", None)
            effective_workers = config_workers if config_workers is not None and config_workers > 0 else 4

        executor = LocalExecutor(max_workers=effective_workers)
        result = executor.run(dag=active_dag, config=self.config)
        return result
