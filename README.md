# AtlasML

> **A generic, reusable, domain-agnostic framework for defining, visualizing, validating, and executing machine-learning and data-processing pipelines.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.9+](https://img.shields.io/badge/Python-3.9%2B-brightgreen.svg)](https://www.python.org/)
[![Tests: Passing](https://img.shields.io/badge/Tests-96%20Passed-success.svg)](tests/)

---

## 1. What is AtlasML?

AtlasML is built on a clear, decoupled mental model:

$$\text{Pipeline} = \text{Recipe} + \text{Config} + \text{Tasks} \xrightarrow{\text{DAG Engine}} \text{Flowchart} \xrightarrow{\text{Execution Engine}} \text{Outputs}$$

* **Recipe**: Structural topology defining step names, task dotted paths, and upstream dependencies. Zero business parameters.
* **Config**: Runtime configuration containing hyperparameter values, file paths, and environment settings.
* **Tasks**: Modular Python classes implementing the `execute(input_context)` contract.
* **DAG Engine**: Automatically constructs, semantically validates, checks for cycles, and calculates parallel execution waves.
* **Mandatory Flowchart**: The moment a valid DAG is created, **AtlasML always automatically generates and displays the DAG flowchart**.
* **Execution Engine**: Local multi-threaded executor with dependency-aware barrier synchronization, provenance-preserving context injection, and cascading failure isolation.

---

## 2. Quick Installation

```bash
git clone https://github.com/atlasml/atlasml.git
cd atlas_ml
pip install -e .

# Install ML example dependencies (Pandas, Scikit-Learn, SHAP)
pip install -e ".[ml]"
```

---

## 3. Mandatory Automatic DAG Flowchart

Whenever a DAG is built or validated, AtlasML renders an intuitive flowchart to your terminal or notebook:

```text
================================================================
 ATLASML PIPELINE DAG FLOWCHART (11 Tasks, 16 Dependencies)
================================================================

--- Layer 1 ---
  +----------------------+
  |   fetch_input_data   |
  +----------------------+
     |
     v downstream: [data_validation]

--- Layer 2 ---
  +----------------------+
  |   data_validation    |
  +----------------------+
     |
     v downstream: [data_preparation]

--- Layer 3 ---
  +----------------------+
  |   data_preparation   |
  +----------------------+
     |
     v downstream: [feature_selection]

--- Layer 4 ---
  +----------------------+
  |  feature_selection   |
  +----------------------+
     |
     v downstream: [train_test_split]

--- Layer 5 ---
  +----------------------+
  |   train_test_split   |
  +----------------------+
     |
     v downstream: [decision_tree_trainer, model_evaluator, ...]

--- Layer 6 ---
  +-----------------------+
  | decision_tree_trainer |
  +-----------------------+
     |
     v downstream: [model_evaluator, rule_generator, shap_explainer, defect_predictor]

--- Layer 7 [Parallel Execution Wave: 3 tasks] ---
  +----------------------+
  |   model_evaluator    |
  +----------------------+
     (Pipeline Output / Leaf)
  +----------------------+
  |    rule_generator    |
  +----------------------+
     |
     v downstream: [rule_evaluator]
  +----------------------+
  |    shap_explainer    |
  +----------------------+
     |
     v downstream: [defect_predictor]

--- Layer 8 [Parallel Execution Wave: 2 tasks] ---
  +----------------------+
  |   defect_predictor   |
  +----------------------+
     (Pipeline Output / Leaf)
  +----------------------+
  |    rule_evaluator    |
  +----------------------+
     (Pipeline Output / Leaf)
================================================================
```

---

## 4. CLI Usage

```bash
# Validate pipeline & view automatic flowchart
atlasml validate \
    --recipe examples/defect_detection/recipes/defect_detection_parallel.json \
    --config examples/defect_detection/configs/plant_a_config.json

# Execute pipeline with 4 parallel worker threads
atlasml run \
    --recipe examples/defect_detection/recipes/defect_detection_parallel.json \
    --config examples/defect_detection/configs/plant_a_config.json \
    --workers 4

# Export Mermaid diagram syntax
atlasml visualize \
    --recipe examples/defect_detection/recipes/defect_detection_parallel.json \
    --mode mermaid
```

---

## 5. Python API Usage

```python
from atlasml.core.pipeline import Pipeline

# Instantiate pipeline from files
pipeline = Pipeline.from_files(
    recipe_path="examples/defect_detection/recipes/defect_detection_parallel.json",
    config_path="examples/defect_detection/configs/plant_a_config.json"
)

# Validate and automatically display flowchart
pipeline.validate()

# Execute pipeline
result = pipeline.run(max_workers=4)

# Print execution summary table
print(result.summary())

# Access outputs with explicit provenance
accuracy = result.get_output("model_evaluator", "metrics")["accuracy"]
rules = result.get_output("rule_generator", "extracted_rules")
print(f"Accuracy: {accuracy:.2%}, Rules extracted: {len(rules)}")
```

---

## 6. Project Architecture & Documentation

Comprehensive documentation is provided in the [`docs/`](docs/) directory:

* [Architecture Guide](docs/architecture.md)
* [Getting Started](docs/getting_started.md)
* [Installation Guide](docs/installation.md)
* [Recipe Specification](docs/recipe.md)
* [Configuration Guide](docs/configuration.md)
* [Task Authoring](docs/tasks.md)
* [Task Context & Provenance](docs/context.md)
* [DAG Engine](docs/dag.md)
* [Execution Engine](docs/execution.md)
* [Parallel Execution Deep Dive](docs/parallel_execution.md)
* [DAG Visualization](docs/visualization.md)
* [Error Handling & Cascades](docs/error_handling.md)
* [Logging System](docs/logging.md)
* [Testing Guide & 15 Cases](docs/testing.md)
* [Steel Defect Detection Example](docs/defect_detection_example.md)
* [Extending AtlasML](docs/extending_atlasml.md)
* [FAQ](docs/faq.md)
* [Troubleshooting](docs/troubleshooting.md)

---

## 7. Interactive Tutorials & Developer Guides

Explore the dedicated Jupyter notebook tutorials:
* [`notebooks/01_atlasml_sequential_pipeline.ipynb`](notebooks/01_atlasml_sequential_pipeline.ipynb) — **Strictly Sequential (Series) Pipeline**: Single-path linear execution, invariant verification (`dag.get_execution_waves()`), serial execution (`max_workers=1`), and developer guide.
* [`notebooks/02_atlasml_parallel_pipeline.ipynb`](notebooks/02_atlasml_parallel_pipeline.ipynb) — **Dependency-Aware Parallel Pipeline**: Concurrency waves, multi-threaded execution (`max_workers=4`), fan-in provenance, diamond DAG authoring, and developer guide.

---

## 8. License

MIT License. Copyright (c) 2026 AtlasML Framework Contributors.
