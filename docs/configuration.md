# Pipeline Configuration Guide

## 1. What is Configuration?

In **AtlasML**, the **Configuration** holds all runtime, operational, and business parameters required to execute a pipeline:
* File and table locations
* Model hyperparameters
* Feature lists and label column names
* Thresholds and random seeds
* Environment-specific variables

Configuration is kept **strictly separate** from the Recipe.

```text
                 SAME RECIPE (Structural Topology)
                /                |                \
               /                 |                 \
          Plant A Config    Plant B Config    Plant C Config
          (max_depth=3)     (max_depth=5)     (max_depth=4)
```

---

## 2. Configuration Schema Structure

AtlasML configurations follow standard JSON formatting:

```json
{
  "recipe_id": "Diagnosis_Run_2026",
  "max_active_runs": 4,
  "params": {
    "runtime_config": {
      "fetch_input_data": {
        "input_data_path": "data/plant_a_coils.csv"
      },
      "decision_tree_trainer": {
        "max_depth": 4,
        "min_samples_split": 2,
        "criterion": "gini"
      }
    },
    "global_variables": {
      "item_id": "coil_id",
      "target": "defect_flag",
      "plant_code": "PLANT-GARY"
    },
    "Offline_Tables": {
      "raw_features_table": "lakehouse.steel_gary.hot_strip_coils"
    }
  }
}
```

### Key Sections

| Section | Purpose | Access Pattern in Task |
| :--- | :--- | :--- |
| `recipe_id` | Unique run identifier for logging and reporting. | `input_context.configs.get("recipe_id")` |
| `max_active_runs` | Maximum number of concurrent runs allowed. | `input_context.configs.get("max_active_runs")` |
| `params.runtime_config.<step>` | Step-specific runtime arguments. | `input_context.runtime_params` (auto-scoped to current step) |
| `params.global_variables` | Global business constants across all tasks. | `input_context.configs["params"]["global_variables"]` |
| `params.Offline_Tables` | Physical table / dataset references. | `input_context.configs["params"]["Offline_Tables"]` |

---

## 3. Scoped Task Access (`runtime_params`)

When a task executes, the AtlasML execution engine automatically extracts the sub-dictionary corresponding to that task's step name from `params.runtime_config` and injects it into `input_context.runtime_params`.

```python
class DecisionTreeTrainer(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        # Scoped directly to this step's runtime_config:
        max_depth = input_context.runtime_params.get("max_depth", 3)
        criterion = input_context.runtime_params.get("criterion", "gini")
        ...
```

---

## 4. Multi-Environment Reuse Example

Consider two different manufacturing plants sharing the exact same defect detection recipe:

### Plant A Configuration (`plant_a_config.json`)
```json
{
  "recipe_id": "Plant_A_Defect_Diagnosis",
  "params": {
    "runtime_config": {
      "fetch_input_data": {"input_data_path": "data/plant_a.csv"},
      "decision_tree_trainer": {"max_depth": 3}
    },
    "global_variables": {"plant_code": "PLANT-A-GARY"}
  }
}
```

### Plant B Configuration (`plant_b_config.json`)
```json
{
  "recipe_id": "Plant_B_Defect_Diagnosis",
  "params": {
    "runtime_config": {
      "fetch_input_data": {"input_data_path": "data/plant_b.csv"},
      "decision_tree_trainer": {"max_depth": 5}
    },
    "global_variables": {"plant_code": "PLANT-B-MON-VALLEY"}
  }
}
```

Both configurations execute against `defect_detection_parallel.json` with zero code modifications.
