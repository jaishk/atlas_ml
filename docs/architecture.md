# AtlasML Architecture Guide

## 1. Overview and Core Philosophy

**AtlasML** is a domain-agnostic, open-core Python framework designed for defining, visualizing, validating, and executing machine-learning and data-processing pipelines.

AtlasML strictly enforces the decoupled pipeline equation:

$$\text{Pipeline} = \text{Recipe} + \text{Config} + \text{Tasks} \xrightarrow{\text{DAG Engine}} \text{Flowchart} \xrightarrow{\text{Execution Engine}} \text{Outputs}$$

### The Mental Model

```text
Recipe (Structure & Topology)
   │
   ▼
Recipe Parser & Validator
   │
   ▼
DAG Builder
   │
   ▼
DAG Validator (Cycle & Dependency Checks)
   │
   ▼
DAG Flowchart (Mandatory Automatic Display)
   │
   ▼
Execution Engine (Local Multi-Threaded Barrier)
   │
   ├── Task A (Context: Configs + Inputs)
   │
   ├── Task B (Parallel Concurrency)
   │
   └── Task C (Fan-in Synchronization)
   │
   ▼
Pipeline Outputs & Execution Metrics
```

---

## 2. Layered Architectural Decomposition

AtlasML is structured into 7 distinct, unidirectional architectural layers:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        1. DECLARATIVE LAYER                            │
│   ├── Recipe (JSON/YAML): Defines steps, tasks, dependencies.         │
│   └── Config (JSON/YAML): Defines runtime variables, paths, params.   │
└──────────────────┬───────────────────────────────────┬─────────────────┘
                   ▼                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     2. INGESTION & VALIDATION LAYER                    │
│   ├── RecipeLoader & RecipeValidator (Structural schema rules)         │
│   └── ConfigLoader & ConfigValidator (Parameter consistency)           │
└──────────────────┬───────────────────────────────────┬─────────────────┘
                   ▼                                   │
┌──────────────────────────────────────────────────────┼─────────────────┐
│                          3. DAG ENGINE               │                 │
│   ├── DAGBuilder: Constructs nodes and downstream adjacency links.     │
│   ├── DAGValidator: Kahn's algorithm cycle detection & missing checks. │
│   └── Wave Partitioning: Groups independent tasks into parallel layers │
└──────────────────┬───────────────────────────────────┼─────────────────┘
                   ▼                                   │
┌──────────────────────────────────────────────────────┼─────────────────┐
│                 4. MANDATORY VISUALIZATION LAYER     │                 │
│   ├── ASCIIFlowchartGenerator: Box-and-arrow terminal flowcharts.      │
│   ├── MermaidGenerator: Markdown diagrams.                             │
│   └── Jupyter Hook: Native rich HTML/SVG rendering in notebooks.       │
└──────────────────┬───────────────────────────────────┼─────────────────┘
                   ▼                                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                      5. EXECUTION & CONTEXT ENGINE                     │
│   ├── TaskRegistry: Dynamic reflection & class caching.                │
│   ├── LocalExecutor: Multi-threaded dependency-aware worker pool.      │
│   ├── TaskContext Builder: Injects configs, runtime_params, inputs.    │
│   └── ExecutionContextStore: Thread-safe synchronized in-memory state. │
└──────────────────┬─────────────────────────────────────────────────────┘
                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     6. OUTPUTS & REPORTING LAYER                       │
│   └── PipelineRunResult: Status, execution duration, task metrics.     │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Separation of Concerns

### Recipe vs. Config vs. Task

| Component | Responsibility | Contents |
| :--- | :--- | :--- |
| **Recipe** | Workflow topology | Step names, concrete Python task dotted paths, and upstream dependency lists. Contains **zero** business values. |
| **Config** | Business/runtime parameters | Input/output file paths, hyperparameters, column mappings, database table names. Contains **zero** workflow topology. |
| **Task** | Pure Python computational logic | Feature engineering, model fitting, metric calculation. Contains **zero** hardcoded pipeline orchestration. |

---

## 4. In-Memory Execution & Provenance

AtlasML preserves explicit provenance for all upstream outputs:

```python
# Upstream tasks: 'decision_tree_trainer' and 'shap_explainer'
model = input_context.get_input("decision_tree_trainer", "model")
driver = input_context.get_input("shap_explainer", "top_risk_driver")
```

This prevents dictionary key collisions across steps and provides an immutable audit trail of which step produced which artifact.
