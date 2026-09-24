# Task Context & Output Provenance Guide

## 1. Understanding `TaskContext`

The `TaskContext` object is the unified runtime envelope supplied to `Task.execute()`. It encapsulates everything a task needs to execute without relying on global mutable state:

```text
input_context
├── configs          -> Full pipeline configuration dictionary
├── runtime_params   -> Scoped configuration parameters for this specific step
└── task_inputs      -> Outputs from all direct upstream tasks, keyed by step name
```

---

## 2. API Reference & Access Patterns

`TaskContext` implements Python's `Mapping` protocol, supporting both attribute notation and dictionary lookup:

```python
# Attribute access
global_vars = input_context.configs.get("params", {}).get("global_variables", {})
step_params = input_context.runtime_params
upstream_data = input_context.task_inputs

# Dictionary access (fully compatible)
step_params = input_context["runtime_params"]
```

---

## 3. Upstream Output Provenance (`get_input`)

When a task has multiple upstream dependencies, outputs from each upstream task are namespaced strictly under that task's step name.

AtlasML provides a dedicated convenience accessor:

```python
input_context.get_input(upstream_task: str, key: Optional[str] = None, default: Any = None)
```

### Scenario: Single Upstream Dependency

```python
# Recipe: "data_cleaner" depends on "data_loader"
df = input_context.get_input("data_loader", "raw_dataframe")
```

### Scenario: Multiple Upstream Dependencies (Fan-In)

```python
# Recipe: "defect_predictor" depends on ["decision_tree_trainer", "shap_explainer"]

# 1. Fetch trained model object from trainer step
model = input_context.get_input("decision_tree_trainer", "model")

# 2. Fetch top risk driver from SHAP explainer step
top_driver = input_context.get_input("shap_explainer", "top_risk_driver")

# 3. Safe fallback if key is missing
threshold = input_context.get_input("decision_tree_trainer", "custom_threshold", default=0.5)
```

### Why Provenance Matters

If both `task_b` and `task_c` return an output key named `"metrics"`:
* In unstructured frameworks, one key would overwrite the other.
* In AtlasML:
  ```python
  metrics_b = input_context.get_input("task_b", "metrics")
  metrics_c = input_context.get_input("task_c", "metrics")
  ```
  Both remain perfectly isolated, unambiguous, and traceable.
