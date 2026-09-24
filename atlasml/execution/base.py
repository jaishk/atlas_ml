"""
Base execution engine interface.
"""

from abc import ABC, abstractmethod
from atlasml.config.parser import Config
from atlasml.dag.graph import DAG
from atlasml.execution.result import PipelineRunResult


class BaseExecutor(ABC):
    """Abstract base class for all AtlasML execution engines."""

    @abstractmethod
    def run(self, dag: DAG, config: Config) -> PipelineRunResult:
        """
        Execute the pipeline DAG with the given configuration.

        Args:
            dag: Validated pipeline DAG.
            config: Pipeline configuration instance.

        Returns:
            PipelineRunResult detailing execution status, metrics, and outputs.
        """
        pass
