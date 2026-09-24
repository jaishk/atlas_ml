# Pipeline & Task Logging Guide

## 1. Logging Architecture

AtlasML features a clean, high-visibility logging system designed for both interactive terminal sessions and production log aggregators.

### Event Format Examples

```text
[PIPELINE START] 'Plant_A_Defect_Diagnosis' with 11 step(s)
[START] fetch_input_data
[SUCCESS] fetch_input_data (0.01s)

[START] data_validation
[SUCCESS] data_validation (0.00s)

[START] model_evaluator
[START] rule_generator
[START] shap_explainer

[SUCCESS] model_evaluator (0.01s)
[SUCCESS] rule_generator (0.00s)
[SUCCESS] shap_explainer (1.11s)

[PIPELINE SUCCESS] 'Plant_A_Defect_Diagnosis' in 2.71s
```

---

## 2. Event Tag Specifications

| Tag | Level | Meaning | Output Details |
| :--- | :--- | :--- | :--- |
| `[PIPELINE START]` | INFO | Pipeline execution commenced. | Pipeline ID and total task count. |
| `[START]` | INFO | Task worker dispatched and executing. | Step name. |
| `[SUCCESS]` | INFO | Task completed successfully. | Step name and high-precision duration in seconds (`(2.41s)`). |
| `[FAILED]` | ERROR | Task raised an unhandled exception. | Step name, duration, and exception message. |
| `[SKIPPED]` | WARNING | Task bypassed due to upstream failure. | Step name and specific upstream trigger reason. |
| `[PIPELINE SUCCESS]` | INFO | All tasks finished successfully. | Pipeline ID and total elapsed runtime. |
| `[PIPELINE FAILED]` | ERROR | Pipeline concluded with failures. | Pipeline ID and total elapsed runtime. |

---

## 3. High-Precision Execution Timing

Task timing is captured using Python's `time.perf_counter()` inside the `TaskTimer` context manager:

```python
with TaskTimer() as timer:
    raw_output = task_instance.execute(context)

# Duration is accurate to sub-millisecond precision
duration = timer.duration
```

---

## 4. ANSI Color Formatting

When output is directed to an interactive terminal (`sys.stdout.isatty() == True`), tags are formatted with distinct ANSI colors:
* `[SUCCESS]`: Bold Green
* `[START]`: Bold Blue
* `[FAILED]`: Bold Red
* `[SKIPPED]`: Bold Yellow

When output is piped to a file or CI/CD runner, ANSI color codes are automatically stripped to keep log files clean.
