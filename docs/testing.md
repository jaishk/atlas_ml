# Testing & Validation Guide

## 1. Testing Philosophy

AtlasML treats test coverage and validation as first-class architectural deliverables. The framework is tested against 100% of the core DAG topology permutations, execution race conditions, and failure cascades.

---

## 2. Running the Test Suite

Execute the full suite of unit and integration tests using `pytest`:

```bash
# Run all tests with verbose output
python -m pytest tests -v

# Run with test coverage report
python -m pytest tests --cov=atlasml --cov-report=term-missing
```

---

## 3. The 15 Mandatory Execution Cases

AtlasML explicitly verifies and tests all 15 execution cases defined in the Master Development Specification:

| Case | Scenario | Verified In | Invariant Checked |
| :--- | :--- | :--- | :--- |
| **Case 1** | Single Task | `test_all_15_cases.py` | Standalone root task executes and captures output. |
| **Case 2** | Sequential Tasks ($A \rightarrow B \rightarrow C$) | `test_all_15_cases.py` | Data passes sequentially across multi-step chains. |
| **Case 3** | Parallel Tasks ($A \rightarrow [B, C] \rightarrow D$) | `test_all_15_cases.py` | Independent sibling tasks run concurrently in parallel. |
| **Case 4** | Fan-Out ($A \rightarrow [B, C, D]$) | `test_all_15_cases.py` | Single output safely broadcasts to multiple downstream tasks. |
| **Case 5** | Fan-In ($[B, C] \rightarrow D$) | `test_all_15_cases.py` | Task D waits at barrier until both B and C finish. |
| **Case 6** | Multiple Levels | `test_all_15_cases.py` | Multi-tiered deep dependency trees resolve in wave order. |
| **Case 7** | Circular Dependency | `test_all_15_cases.py` | Directed cycles ($A \rightarrow B \rightarrow A$) are detected and rejected. |
| **Case 8** | Missing Upstream Task | `test_all_15_cases.py` | Dangling upstream references raise `MissingDependencyError`. |
| **Case 9** | Task Import Failure | `test_all_15_cases.py` | Unresolvable module dotted paths raise `TaskImportError`. |
| **Case 10** | Task Runtime Failure | `test_all_15_cases.py` | Unhandled exceptions inside `execute()` transition task to `FAILED`. |
| **Case 11** | Upstream Task Failure | `test_all_15_cases.py` | Upstream failure triggers cascading skip on downstream tasks. |
| **Case 12** | Multiple Upstream Failure | `test_all_15_cases.py` | If B fails and C succeeds in $[B, C] \rightarrow D$, D is marked `SKIPPED`. |
| **Case 13** | Empty Output | `test_all_15_cases.py` | `None` or `{}` outputs normalize safely without crashing downstream. |
| **Case 14** | Large Output | `test_all_15_cases.py` | 100,000+ row matrices pass zero-copy without memory bloat. |
| **Case 15** | Configuration Error | `test_all_15_cases.py` | Malformed config schemas fail fast during pre-flight validation. |

---

## 4. How to Unit Test Custom Tasks

To test your own tasks in isolation, instantiate `TaskContext` directly without running an entire pipeline:

```python
import pytest
from atlasml.core.context import TaskContext
from my_package.tasks import CleanDataTask

def test_clean_data_task():
    # Mock inputs
    mock_inputs = {
        "raw_loader": {"records": [10, 20, None, 40]}
    }
    context = TaskContext(
        configs={"global_threshold": 50},
        runtime_params={"impute_strategy": "mean"},
        task_inputs=mock_inputs
    )

    task = CleanDataTask()
    output = task.execute(context)

    assert "cleaned_records" in output
    assert None not in output["cleaned_records"]
```
