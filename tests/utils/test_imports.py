"""Tests for dynamic task importing."""

import pytest
from atlasml.core.exceptions import InvalidTaskContractError, TaskImportError
from atlasml.core.task import BaseTask
from atlasml.utils.imports import import_task_class


class DummyValidTask(BaseTask):
    def execute(self, input_context):
        return {"ok": True}


class DummyNotATask:
    """Class lacking execute() method."""
    pass


def test_import_valid_class():
    # Import class defined in this test module
    cls = import_task_class("tests.utils.test_imports.DummyValidTask")
    assert cls.__name__ == "DummyValidTask"
    assert issubclass(cls, BaseTask)
    instance = cls()
    assert instance.execute(None) == {"ok": True}


def test_import_invalid_path_format():
    with pytest.raises(TaskImportError, match="Expected dotted path"):
        import_task_class("NotDottedPath")

    with pytest.raises(TaskImportError, match="non-empty string"):
        import_task_class("")  # type: ignore


def test_import_nonexistent_module():
    with pytest.raises(TaskImportError, match="Could not import module 'non_existent_module_xyz'"):
        import_task_class("non_existent_module_xyz.MyTask")


def test_import_nonexistent_class():
    with pytest.raises(TaskImportError, match="has no class or attribute named 'NonExistentClass'"):
        import_task_class("tests.utils.test_imports.NonExistentClass")


def test_import_not_a_class():
    # Attempt to import a module function or constant
    with pytest.raises(InvalidTaskContractError, match="is not a class"):
        import_task_class("tests.utils.test_imports.test_import_not_a_class")


def test_import_missing_execute():
    with pytest.raises(InvalidTaskContractError, match="does not implement the mandatory 'execute"):
        import_task_class("tests.utils.test_imports.DummyNotATask")
