# Error Handling & Diagnostics Guide

## 1. Exception Hierarchy

All AtlasML exceptions inherit from the unified base class `AtlasMLError`. This ensures that downstream applications can reliably trap any pipeline error:

```text
AtlasMLError
├── RecipeError
│   ├── RecipeNotFoundError
│   └── RecipeValidationError
├── ConfigError
│   ├── ConfigNotFoundError
│   └── ConfigValidationError
├── DAGError
│   ├── EmptyDAGError
│   ├── MissingDependencyError
│   └── CircularDependencyError
├── TaskError
│   ├── TaskNotFoundError
│   ├── TaskImportError
│   ├── InvalidTaskContractError
│   └── TaskExecutionError
└── PipelineError
    └── PipelineExecutionError
```

---

## 2. Common Error Scenarios & Diagnostics

### 2.1 Circular Dependency (`CircularDependencyError`)

* **Cause**: Task A depends on B, which depends on A ($A \rightarrow B \rightarrow A$), or a multi-hop loop.
* **Diagnosis**: AtlasML prints the exact traced cycle:
  ```text
  CircularDependencyError: Circular dependency detected in pipeline DAG: step_a -> step_b -> step_a
  ```
* **Resolution**: Inspect the `upstream` arrays of the reported steps and eliminate the cyclic edge.

### 2.2 Missing Upstream Step (`MissingDependencyError`)

* **Cause**: A task lists an upstream step name that does not exist in the recipe's `steps` dictionary.
* **Diagnosis**:
  ```text
  MissingDependencyError: Step 'train_model' declares upstream dependency 'clean_data_typo', which does not exist in the recipe.
  ```
* **Resolution**: Verify spelling of step names in the `upstream` list.

### 2.3 Task Import Failure (`TaskImportError`)

* **Cause**: The Python dotted path in `"task"` cannot be resolved on `sys.path`.
* **Diagnosis**:
  ```text
  TaskImportError: Failed to dynamically import task 'my_pkg.tasks.MissingTrainer'.
  Details: ModuleNotFoundError: No module named 'my_pkg'
  ```
* **Resolution**: Ensure the package is installed in your Python environment or the project root is in `PYTHONPATH`.

### 2.4 Task Contract Violation (`InvalidTaskContractError`)

* **Cause**: The imported object is not a class, or does not implement the mandatory `execute(self, input_context)` method.
* **Diagnosis**:
  ```text
  InvalidTaskContractError: Task 'project.tasks.BadTask' violates AtlasML task contract: Class 'BadTask' does not implement the mandatory 'execute(self, input_context)' method.
  ```
* **Resolution**: Ensure your task defines `def execute(self, input_context: TaskContext) -> Dict[str, Any]:`.

---

## 3. Runtime Task Failure & Cascading Skips

When a task raises an unhandled exception inside `execute()`:
1. The error message and full traceback are recorded in `TaskExecutionResult.error`.
2. The task status transitions to `FAILED`.
3. The executor scans all pending tasks. Any task that depends directly or transitively on the failed task is transitioned immediately to `SKIPPED` with reason:
   ```text
   Upstream dependency '<task_name>' failed.
   ```
4. **Independent Sibling Branches Continue**: Any sibling branches that do not depend on the failed task continue executing to completion.
5. `PipelineRunResult.success` is marked `False`, and the summary table highlights failed and skipped tasks.
