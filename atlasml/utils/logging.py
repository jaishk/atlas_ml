"""
Logging utilities for AtlasML pipelines and tasks.
"""

import logging
import sys
import time
from typing import Optional


class PipelineLogger:
    """Specialized logger providing standard AtlasML formatted log output."""

    # ANSI escape sequences for terminal readability
    COLORS = {
        "START": "\033[94m",     # Blue
        "SUCCESS": "\033[92m",   # Green
        "FAILED": "\033[91m",    # Red
        "SKIPPED": "\033[93m",   # Yellow
        "INFO": "\033[96m",      # Cyan
        "RESET": "\033[0m",
        "BOLD": "\033[1m",
    }

    def __init__(self, name: str = "atlasml", use_colors: bool = True):
        self.logger = logging.getLogger(name)
        self.use_colors = use_colors and sys.stdout.isatty()
        self._ensure_handler()

    def _ensure_handler(self) -> None:
        if not self.logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            formatter = logging.Formatter(
                fmt="%(message)s"
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
            self.logger.propagate = False

    def _format_tag(self, tag: str) -> str:
        if not self.use_colors:
            return f"[{tag}]"
        color = self.COLORS.get(tag, "")
        reset = self.COLORS["RESET"]
        bold = self.COLORS["BOLD"]
        return f"{bold}{color}[{tag}]{reset}"

    def info(self, message: str) -> None:
        self.logger.info(message)

    def warning(self, message: str) -> None:
        tag = self._format_tag("WARNING")
        self.logger.warning(f"{tag} {message}")

    def error(self, message: str) -> None:
        tag = self._format_tag("ERROR")
        self.logger.error(f"{tag} {message}")

    def log_task_start(self, task_name: str) -> None:
        tag = self._format_tag("START")
        self.logger.info(f"{tag} {task_name}")

    def log_task_success(self, task_name: str, duration: float) -> None:
        tag = self._format_tag("SUCCESS")
        self.logger.info(f"{tag} {task_name} ({duration:.2f}s)")

    def log_task_failed(self, task_name: str, duration: float, error_msg: Optional[str] = None) -> None:
        tag = self._format_tag("FAILED")
        detail = f" - Error: {error_msg}" if error_msg else ""
        self.logger.error(f"{tag} {task_name} ({duration:.2f}s){detail}")

    def log_task_skipped(self, task_name: str, reason: str) -> None:
        tag = self._format_tag("SKIPPED")
        self.logger.warning(f"{tag} {task_name} - Reason: {reason}")

    def log_pipeline_start(self, pipeline_id: str, total_tasks: int) -> None:
        tag = self._format_tag("PIPELINE START")
        self.logger.info(f"{tag} '{pipeline_id}' with {total_tasks} step(s)")

    def log_pipeline_finish(self, pipeline_id: str, duration: float, success: bool) -> None:
        status_tag = "SUCCESS" if success else "FAILED"
        tag = self._format_tag(f"PIPELINE {status_tag}")
        self.logger.info(f"{tag} '{pipeline_id}' in {duration:.2f}s")


# Global default logger instance
logger = PipelineLogger()


class TaskTimer:
    """Context manager for tracking task execution time."""

    def __init__(self):
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.duration: float = 0.0

    def __enter__(self) -> "TaskTimer":
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.end_time = time.perf_counter()
        self.duration = self.end_time - self.start_time
