"""Tests for TaskStatus enum and properties."""

import pytest
from atlasml.core.status import TaskStatus


def test_task_status_values():
    assert TaskStatus.PENDING == "PENDING"
    assert TaskStatus.RUNNING == "RUNNING"
    assert TaskStatus.SUCCESS == "SUCCESS"
    assert TaskStatus.FAILED == "FAILED"
    assert TaskStatus.SKIPPED == "SKIPPED"


def test_task_status_terminal_states():
    assert not TaskStatus.PENDING.is_terminal
    assert not TaskStatus.RUNNING.is_terminal
    assert TaskStatus.SUCCESS.is_terminal
    assert TaskStatus.FAILED.is_terminal
    assert TaskStatus.SKIPPED.is_terminal


def test_task_status_convenience_flags():
    assert TaskStatus.SUCCESS.is_success
    assert not TaskStatus.FAILED.is_success

    assert TaskStatus.FAILED.is_failed
    assert not TaskStatus.SUCCESS.is_failed

    assert TaskStatus.SKIPPED.is_skipped
    assert not TaskStatus.RUNNING.is_skipped


def test_task_status_string_representation():
    assert str(TaskStatus.PENDING) == "PENDING"
    assert str(TaskStatus.SUCCESS) == "SUCCESS"
