# Task Authoring & Development Guide

## 1. The Task Interface Contract

In **AtlasML**, a **Task** encapsulates an isolated unit of computational or machine learning logic.

Every Task must implement the `execute` method:

```python
from typing import Any, Dict
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask

class MyCustomTask(BaseTask):
    """Custom data processing or modeling task."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        """
        Execute business logic.

        Args:
            input_context: TaskContext containing configs, runtime_params,
                           and upstream task_inputs.

        Returns:
            Dictionary of output artifacts, metrics, models, or data.
        """
        # 1. Extract configurations
        params = input_context.runtime_params

        # 2. Extract upstream inputs
        upstream_data = input_context.get_input("upstream_step_name")

        # 3. Perform ML or computational logic
        result_artifact = {"computed": 100}

        # 4. Return results dictionary
        return {
            "artifact": result_artifact
        }
```

---

## 2. Duck Typing Support

While inheriting from `BaseTask` is recommended for IDE autocomplete and type safety, AtlasML also supports **duck typing**. Any Python class defining an `execute(self, input_context)` method satisfies the `TaskProtocol`:

```python
class DuckTypedTask:
    def execute(self, input_context):
        return {"status": "ok"}
```

---

## 3. Task Execution Lifecycle

During a pipeline run, each task transitions through a deterministic lifecycle:

```text
Recipe Dotted Path
       │
       ▼
1. Dynamic Import & Verification (TaskRegistry)
       │
       ▼
2. Instantiation (TaskClass())
       │
       ▼
3. Upstream Output Collection (TaskContext assembly)
       │
       ▼
4. [START] Logging & High-Precision Timer Start
       │
       ▼
5. task.execute(input_context)
       │
   ┌───┴──────────────────────────────┐
   ▼                                  ▼
[SUCCESS]                          [FAILED]
Capture & Store Outputs            Capture Exception Traceback
Trigger Downstream Ready Tasks     Mark Downstream Dependents SKIPPED
```

---

## 4. Best Practices for Task Design

1. **Keep Tasks Stateless**: Do not store run-specific state in `self`. Use `input_context` and return new outputs.
2. **Treat Inputs as Read-Only**: In multi-threaded execution, multiple downstream tasks may access the same upstream dictionary or DataFrame concurrently. Never mutate `input_context.task_inputs` in place.
3. **Explicit Namespacing**: Always return a dictionary with descriptive keys so downstream tasks can query `input_context.get_input("my_task", "key")` cleanly.
4. **Graceful Empty Outputs**: If a step produces no output, return an empty dictionary `{}` or `None`. AtlasML normalizes `None` to `{}` automatically.
