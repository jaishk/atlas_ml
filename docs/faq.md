# Frequently Asked Questions (FAQ)

### 1. Why build AtlasML instead of using Airflow, Prefect, or Kubeflow?
Orchestrators like Airflow and Kubeflow require external database daemons, worker processes, Kubernetes clusters, or cloud accounts. They are designed for enterprise infrastructure scheduling, not for rapid local experiment iteration and modular task development. AtlasML provides software engineering structure, topological validation, parallel execution, and instant flowchart visibility locally with **zero external daemons**.

### 2. Why is the DAG flowchart displayed automatically upon every build?
A major pain point in pipeline development is discovering dependency mistakes after waiting minutes for execution to fail. In AtlasML, **the flowchart is an automatic, mandatory pre-flight contract**. Seeing the topology before execution guarantees that branching, fan-in, and task ordering match the developer's intent.

### 3. Can I use AtlasML with PyTorch, TensorFlow, or XGBoost?
**Yes.** AtlasML is domain-agnostic and library-agnostic. Any Python code that can run inside a Python method can run inside `Task.execute()`. PyTorch models, XGBoost estimators, NLP transformers, or OpenCV image pipelines run natively without modification.

### 4. How are large DataFrames and datasets handled in memory?
In V1, `LocalExecutor` passes outputs in-memory using object references. This avoids the severe serialization and deserialization penalties of multi-process or networked systems. Because Python handles objects by reference, a 500 MB Pandas DataFrame or NumPy array is passed to downstream tasks in microseconds with zero memory duplication.

### 5. Is AtlasML thread-safe?
**Yes.** The `ExecutionContextStore` coordinates all status transitions and output artifact registrations using re-entrant thread locks (`threading.RLock`).

### 6. Can one Recipe be shared across different business units?
**Yes.** This is a core architectural goal of AtlasML. The Recipe specifies **what** to run and **how** it connects; the Config specifies **which** parameters, tables, and paths to use. One Recipe can serve dozens of plants or models.

### 7. Does AtlasML require Graphviz to be installed on my machine?
**No.** AtlasML includes a built-in terminal box-drawing engine that generates clean ASCII and Unicode flowcharts directly to `stdout`. It requires no external C libraries or system packages.
