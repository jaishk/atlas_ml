"""Tests for logging utilities and task timers."""

import time
import pytest
from atlasml.utils.logging import PipelineLogger, TaskTimer


def test_task_timer():
    with TaskTimer() as timer:
        time.sleep(0.05)
    assert timer.duration >= 0.04
    assert timer.start_time > 0
    assert timer.end_time >= timer.start_time


def test_pipeline_logger(capsys):
    logger = PipelineLogger(name="test_logger", use_colors=False)
    logger.log_task_start("task_1")
    logger.log_task_success("task_1", 1.23)
    logger.log_task_failed("task_2", 0.45, "Out of bounds error")
    logger.log_task_skipped("task_3", "Upstream task_2 failed")
    logger.log_pipeline_start("pipeline_xyz", 3)
    logger.log_pipeline_finish("pipeline_xyz", 1.68, False)

    captured = capsys.readouterr()
    assert "[START] task_1" in captured.out
    assert "[SUCCESS] task_1 (1.23s)" in captured.out
    assert "[FAILED] task_2 (0.45s) - Error: Out of bounds error" in captured.err or "[FAILED] task_2 (0.45s) - Error: Out of bounds error" in captured.out
    assert "[SKIPPED] task_3 - Reason: Upstream task_2 failed" in captured.err or "[SKIPPED] task_3 - Reason: Upstream task_2 failed" in captured.out
    assert "[PIPELINE START] 'pipeline_xyz' with 3 step(s)" in captured.out
    assert "[PIPELINE FAILED] 'pipeline_xyz' in 1.68s" in captured.out
