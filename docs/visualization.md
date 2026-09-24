# DAG Visualization Engine & Flowcharts

## 1. The Core Invariant: Always Show DAG Flowchart

In **AtlasML**, the DAG flowchart is **mandatory, not optional**.

Whenever a valid DAG is created (via `pipeline.validate()`, `pipeline.run()`, or the CLI), AtlasML **automatically generates and displays the visual DAG flowchart** before pipeline execution commences.

```text
Recipe + Config
       │
       ▼
DAG Builder & Validator
       │
       ▼
┌─────────────────────────────────┐
│     AUTOMATIC DAG FLOWCHART     │
│   (Always Rendered to User)     │
└─────────────────────────────────┘
       │
       ▼
Execution Engine
```

---

## 2. Visualization Backends

AtlasML provides three coordinated visualization modalities:

### 2.1 Terminal / ASCII Box-Drawing (`ascii_flowchart.py`)
* Zero external system dependencies (no Graphviz or binary requirements).
* Detects terminal encoding; uses clean Unicode box characters (`┌─┐`, `│`, `▼`) on UTF-8 terminals and falls back automatically to standard ASCII (`+-+`, `|`, `v`) on legacy consoles.
* Displays parallel execution waves, downstream connection arrows, and a complete dependency matrix.

### 2.2 Mermaid.js Markdown Generator (`mermaid.py`)
* Produces standard Mermaid graph definitions (`graph TD; ...`).
* Can be copied directly into Markdown documentation, GitHub pull requests, or Notion boards.

### 2.3 Interactive Jupyter Hook
* Automatically detects when running inside an active IPython/Jupyter kernel.
* Renders rich graphical diagrams directly inside the notebook output cell using `IPython.display`.

---

## 3. Visualization Examples

### Diamond Workflow Flowchart

```text
================================================================
 ATLASML PIPELINE DAG FLOWCHART (4 Tasks, 4 Dependencies)
================================================================

--- Layer 1 ---
  +----------------------+
  |   train_test_split   |
  +----------------------+
     |
     v downstream: [train_rf, train_xgb]

--- Layer 2 [Parallel Execution Wave: 2 tasks] ---
  +----------------------+
  |       train_rf       |
  +----------------------+
     |
     v downstream: [evaluate_models]
  +----------------------+
  |      train_xgb       |
  +----------------------+
     |
     v downstream: [evaluate_models]

--- Layer 3 ---
  +----------------------+
  |   evaluate_models    |
  +----------------------+
     (Pipeline Output / Leaf)

----------------------------------------------------------------
 Task Dependency Matrix:
----------------------------------------------------------------
  * train_test_split | Upstream: None (Root)     | Downstream: train_rf, train_xgb
  * train_rf         | Upstream: train_test_split| Downstream: evaluate_models
  * train_xgb        | Upstream: train_test_split| Downstream: evaluate_models
  * evaluate_models  | Upstream: train_rf, train_xgb | Downstream: None (Leaf)
================================================================
```

### Mermaid Diagram Code

```mermaid
graph TD
    train_test_split["train_test_split"]
    train_rf["train_rf"]
    train_xgb["train_xgb"]
    evaluate_models["evaluate_models"]
    train_test_split --> train_rf
    train_test_split --> train_xgb
    train_rf --> evaluate_models
    train_xgb --> evaluate_models
```
