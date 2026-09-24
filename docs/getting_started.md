# Getting Started with AtlasML

This 5-minute quickstart walks through creating and running your first AtlasML pipeline.

---

## 1. Quick Installation

```bash
cd atlas_ml
pip install -e .
```

---

## 2. Define a Custom Task

Create a file named `my_tasks.py`:

```python
from typing import Any, Dict
from atlasml.core.task import BaseTask
from atlasml.core.context import TaskContext

class LoadDataTask(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        # Read from runtime parameters
        multiplier = input_context.runtime_params.get("multiplier", 10)
        return {"numbers": [1 * multiplier, 2 * multiplier, 3 * multiplier]}

class ComputeSumTask(BaseTask):
    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        # Access output from upstream 'loader' step
        numbers = input_context.get_input("loader", "numbers", [])
        return {"total_sum": sum(numbers)}
```

---

## 3. Define the Recipe (`my_recipe.json`)

The recipe defines the step names, task dotted paths, and upstream dependencies:

```json
{
  "steps": {
    "loader": {
      "task": "my_tasks.LoadDataTask",
      "upstream": []
    },
    "summarizer": {
      "task": "my_tasks.ComputeSumTask",
      "upstream": ["loader"]
    }
  }
}
```

---

## 4. Define the Configuration (`my_config.json`)

The configuration defines the runtime values:

```json
{
  "recipe_id": "quickstart_demo",
  "params": {
    "runtime_config": {
      "loader": {
        "multiplier": 5
      }
    }
  }
}
```

---

## 5. Execute via CLI

```bash
# 1. Validate and view the automatic flowchart
atlasml validate -r my_recipe.json -c my_config.json

# 2. Run the pipeline
atlasml run -r my_recipe.json -c my_config.json
```

---

## 6. Execute via Python API

```python
from atlasml.core.pipeline import Pipeline

# Load pipeline from recipe and config
pipeline = Pipeline.from_files(
    recipe_path="my_recipe.json",
    config_path="my_config.json"
)

# Validate and automatically view flowchart
pipeline.validate()

# Execute pipeline
result = pipeline.run()

# Retrieve output
total = result.get_output("summarizer", "total_sum")
print(f"Total computed: {total}")  # Output: 30
```
