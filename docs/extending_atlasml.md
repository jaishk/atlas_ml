# Extending AtlasML: Developer Guide

AtlasML is designed with clear extension interfaces for tasks, execution engines, and orchestration platforms.

---

## 1. Adding a New Task

To create a new task:
1. Create a Python file in your project (e.g. `my_project/tasks/scaler.py`).
2. Subclass `BaseTask` and implement `execute(self, input_context: TaskContext) -> Dict[str, Any]`:

```python
from typing import Any, Dict
from sklearn.preprocessing import StandardScaler
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask

class RobustStandardScaler(BaseTask):
    """Scales feature matrices using Scikit-Learn StandardScaler."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        X_train = input_context.get_input("train_test_split", "X_train")
        X_test = input_context.get_input("train_test_split", "X_test")

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        return {
            "scaler": scaler,
            "X_train_scaled": X_train_scaled,
            "X_test_scaled": X_test_scaled,
        }
```

3. Register the task in your recipe:
```json
{
  "scaler_step": {
    "task": "my_project.tasks.scaler.RobustStandardScaler",
    "upstream": ["train_test_split"]
  }
}
```

---

## 2. Implementing a Custom Execution Backend

All execution engines in AtlasML inherit from `BaseExecutor`:

```python
from atlasml.execution.base import BaseExecutor
from atlasml.config.parser import Config
from atlasml.dag.graph import DAG
from atlasml.execution.result import PipelineRunResult

class RemoteRayExecutor(BaseExecutor):
    """Executes AtlasML tasks remotely across a Ray compute cluster."""

    def __init__(self, ray_address: str = "auto"):
        self.ray_address = ray_address

    def run(self, dag: DAG, config: Config) -> PipelineRunResult:
        # 1. Connect to Ray cluster
        # 2. Convert DAG waves to Ray remote tasks (@ray.remote)
        # 3. Collect ObjectRefs and return PipelineRunResult
        ...
```

---

## 3. Future Production Integration Points

While AtlasML V1 focuses on zero-dependency local execution, its clean abstraction boundaries allow easy adaptation to production platforms:

### 3.1 Apache Airflow
Because an AtlasML `DAG` already computes roots, leaves, in-degrees, and topological waves, an Airflow DAG generator can translate `recipe.json` into an Airflow Python file by converting each `DAGNode` into a `PythonOperator`.

### 3.2 Docker & Kubernetes
Individual tasks can be mapped to container images where `task` dotted paths are executed inside ephemeral pods with inputs passed through cloud object storage (S3 / GCS).

### 3.3 MLflow & Weights & Biases
Task metrics returned from `execute()` can be intercepted by an execution listener to log parameters and artifacts automatically without modifying task code.
