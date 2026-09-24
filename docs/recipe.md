# Recipe Specification & Authoring Guide

## 1. What is a Recipe?

In **AtlasML**, a **Recipe** defines the **structural topology** of a machine learning or data pipeline:
* Which tasks exist
* Where their Python implementation classes live
* How tasks depend on one another

A Recipe is completely decoupled from business parameters, file paths, and hyperparameters. This allows the same workflow structure to be reused across different plants, environments, or experiment runs.

---

## 2. Recipe V1 Schema Specification

A valid V1 Recipe must be a JSON object containing a top-level `"steps"` dictionary:

```json
{
  "steps": {
    "<step_name>": {
      "task": "<python.dotted.module.path.ClassName>",
      "upstream": ["<upstream_step_name>"]
    }
  }
}
```

### Field Definitions

| Field | Type | Description |
| :--- | :--- | :--- |
| `steps` | `Object` | Key-value mapping of step identifiers to step definitions. |
| `<step_name>` | `String` | Unique alphanumeric identifier for the task node in the DAG. |
| `task` | `String` | Fully-qualified Python dotted path to the task class (e.g. `mypackage.tasks.ModelTrainer`). |
| `upstream` | `List[String]` | List of step names that must complete successfully before this task can execute. For root tasks, this must be `[]`. |

> [!IMPORTANT]
> **V1 Constraint**: Fields such as `env`, `stage`, `memory`, and `cores` are **strictly disallowed** in Recipe V1. These are reserved for future infrastructure-layer extensions.

---

## 3. Workflow Topologies in Recipes

### 3.1 Sequential Workflow ($A \rightarrow B \rightarrow C$)

```json
{
  "steps": {
    "step_a": {
      "task": "project.tasks.DataIngest",
      "upstream": []
    },
    "step_b": {
      "task": "project.tasks.DataClean",
      "upstream": ["step_a"]
    },
    "step_c": {
      "task": "project.tasks.ModelTrain",
      "upstream": ["step_b"]
    }
  }
}
```

### 3.2 Fan-Out / Parallel Workflow ($A \rightarrow [B, C]$)

One upstream task distributes data or models to multiple downstream tasks executing in parallel:

```json
{
  "steps": {
    "prepare_data": {
      "task": "project.tasks.PrepareData",
      "upstream": []
    },
    "train_random_forest": {
      "task": "project.tasks.TrainRF",
      "upstream": ["prepare_data"]
    },
    "train_gradient_boost": {
      "task": "project.tasks.TrainGBM",
      "upstream": ["prepare_data"]
    }
  }
}
```

### 3.3 Fan-In / Synchronization Workflow ($[B, C] \rightarrow D$)

A downstream task waits for multiple parallel branches and receives outputs from both:

```json
{
  "steps": {
    "train_model_a": {
      "task": "project.tasks.TrainA",
      "upstream": []
    },
    "train_model_b": {
      "task": "project.tasks.TrainB",
      "upstream": []
    },
    "ensemble_evaluator": {
      "task": "project.tasks.EnsembleEvaluator",
      "upstream": ["train_model_a", "train_model_b"]
    }
  }
}
```

---

## 4. Recipe Validation Rules

AtlasML validates recipes statically before DAG creation:
1. **Schema Check**: Ingested JSON must contain a non-empty `steps` object.
2. **Task String**: Each step must specify a non-empty `task` string containing at least one dot (`module.ClassName`).
3. **Upstream List**: `upstream` must be a list of non-empty strings.
4. **V1 Disallowed Keys**: An error is raised if `env`, `stage`, `memory`, or `cores` are present.
5. **No Dangling Steps**: All names in `upstream` must exist within `steps`.
6. **Acyclicity**: Circular dependencies ($A \rightarrow B \rightarrow A$) are strictly rejected.
