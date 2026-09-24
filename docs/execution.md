# Execution Engine & Lifecycle Guide

## 1. Local Execution Architecture

In AtlasML V1, the default execution engine is `LocalExecutor`. It executes pipeline tasks locally using a multi-threaded, dependency-aware scheduler (`concurrent.futures.ThreadPoolExecutor`).

---

## 2. Task State Machine

Every task in the pipeline transitions through discrete states managed by the thread-safe `ExecutionContextStore`:

```
               ┌─────────┐
               │ PENDING │
               └────┬────┘
                    │ (all upstream tasks reach SUCCESS)
                    ▼
               ┌─────────┐
               │ RUNNING │
               └──┬───┬──┘
         Success  │   │  Exception Raised
       ┌──────────┘   └──────────┐
       ▼                         ▼
┌─────────┐                 ┌────────┐
│ SUCCESS │                 │ FAILED │
└─────────┘                 └───┬────┘
                                │ (triggers cascading skip)
                                ▼
                           ┌─────────┐
                           │ SKIPPED │
                           └─────────┘
```

### State Definitions

| State | Description |
| :--- | :--- |
| `PENDING` | Task is waiting for upstream dependencies to finish. |
| `RUNNING` | Task has been dispatched to a worker thread and is executing `execute()`. |
| `SUCCESS` | Task completed without errors; output stored in execution context. |
| `FAILED` | Task raised an unhandled exception; error traceback captured. |
| `SKIPPED` | Task was bypassed because one or more upstream dependencies failed or were skipped. |

---

## 3. Dependency-Aware Scheduling Loop

The executor loop coordinates task dispatching:

```python
with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
    while not store.all_terminal(task_names):
        # 1. Scan and cascade skips for tasks with failed upstreams
        self._check_skips(dag, store)

        # 2. Identify ready pending tasks (all upstream in SUCCESS)
        ready_tasks = [
            name for name in task_names
            if name not in in_flight and store.can_run(name, dag.nodes[name].upstream)
        ]

        # 3. Dispatch ready tasks to thread pool
        for task_name in ready_tasks:
            pool.submit(self._execute_single_task, ...)

        # 4. Wait for next completed future and unblock downstream nodes
        ...
```

---

## 4. Execution Reporting (`PipelineRunResult`)

Upon completion, `pipeline.run()` returns a structured `PipelineRunResult`:

```python
result = pipeline.run()

print(f"Pipeline Success: {result.success}")
print(f"Total Duration:   {result.duration:.2f}s")
print(f"Successful Tasks: {result.successful_tasks}")
print(f"Failed Tasks:     {result.failed_tasks}")
print(f"Skipped Tasks:    {result.skipped_tasks}")

# Human-readable summary table
print(result.summary())
```
