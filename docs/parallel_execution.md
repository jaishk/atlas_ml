# Parallel & Concurrent Execution Deep Dive

## 1. What Makes Tasks Parallelizable?

In **AtlasML**, tasks are eligible to run concurrently when:
1. They share no direct or indirect dependency relationships between each other.
2. All of their respective upstream dependencies have already finished in the `SUCCESS` state.

```text
                 ┌──→ Task B (Train Random Forest) ──┐
Task A (Split) ──┤                                   ├──→ Task D (Compare)
                 └──→ Task C (Train XGBoost) ────────┘
```

In this diamond topology:
* `Task B` and `Task C` depend solely on `Task A`.
* Neither `Task B` nor `Task C` depends on the other.
* Once `Task A` finishes, both `Task B` and `Task C` are immediately dispatched to concurrent worker threads.
* `Task D` waits at the **fan-in barrier** until **both** `Task B` and `Task C` finish successfully.

---

## 2. Fan-Out Concurrency

Fan-out occurs when a single task has multiple downstream dependents:

```text
                     ┌──→ Task B (Model 1)
Task A (Preprocess) ─┼──→ Task C (Model 2)
                     └──→ Task D (Rule Generator)
```

### Execution Behavior
* `Task A` runs first as a single thread.
* The moment `Task A` completes, its output is stored in the synchronized `ExecutionContextStore`.
* The scheduler detects that `Task B`, `Task C`, and `Task D` have all their dependencies satisfied.
* All three tasks are queued and executed concurrently across the thread pool up to `max_workers`.

---

## 3. Fan-In Synchronization Barrier

Fan-in occurs when a task requires outputs from multiple upstream tasks:

```text
Task B (Model) ────────┐
                       ├──→ Task D (Defect Predictor)
Task C (Attributions) ─┘
```

### Synchronization Invariants
1. **Barrier Waiting**: `Task D` will **never** start while either `Task B` or `Task C` is `PENDING` or `RUNNING`.
2. **Multiple Upstream Output Aggregation**: When `Task D` is invoked, `input_context.task_inputs` contains both:
   ```python
   {
       "Task B": {"model": <model_object>},
       "Task C": {"feature_importances": {...}}
   }
   ```
3. **Failure Isolation**: If `Task B` fails, `Task D` is immediately transitioned to `SKIPPED`. It does not wait fruitlessly for `Task C` to finish before skipping. However, `Task C` is allowed to complete independently if it was already running.

---

## 4. V1 Concurrency Strategy: Multi-Threading (`ThreadPoolExecutor`)

### Why Multi-Threading was Selected for V1
1. **Zero-Copy Memory Sharing**: In ML pipelines, tasks frequently exchange large Pandas DataFrames, NumPy arrays, and Scikit-Learn models. In a multi-process or network-distributed setup, these objects must be pickled and serialized, which adds substantial overhead. In `ThreadPoolExecutor`, references are passed in-memory in microseconds.
2. **C-Extension GIL Release**: Heavy mathematical computation in NumPy, SciPy, Scikit-Learn, LightGBM, and PyTorch releases Python's Global Interpreter Lock (GIL), enabling true multi-core parallel speedups.
3. **Zero Configuration**: Works on Windows, Linux, and macOS without process-forking quirks (`fork` vs `spawn`).

---

## 5. Limitations of V1 & Future Scalability

| Limitation in V1 | Cause | Future Architecture Roadmap |
| :--- | :--- | :--- |
| Pure Python CPU contention | Python GIL locks pure Python loops. | Add `ProcessPoolExecutor` backend for CPU-bound pure Python tasks. |
| Single-machine memory ceiling | Datasets must fit in local RAM. | Integrate with Ray, Dask, or Spark for distributed DataFrame sharding. |
| In-memory artifact persistence | Outputs evaporate when Python exits. | Add S3/GCS blob storage and MLflow model artifact tracking backend. |
