# Troubleshooting Guide

This guide covers common issues, root causes, and recommended solutions when developing and running AtlasML pipelines.

---

## 1. `TaskImportError: Could not import module ...`

### Symptom
```text
TaskImportError: Failed to dynamically import task 'my_tasks.MyTrainer'.
Details: ModuleNotFoundError: No module named 'my_tasks'
```

### Root Cause
Python cannot find the module on `sys.path`. This typically happens when running the CLI from a directory other than the project root.

### Solution
1. Ensure your current working directory contains the module or package.
2. Or add the directory to your `PYTHONPATH`:
   ```bash
   # Linux / macOS
   export PYTHONPATH="${PYTHONPATH}:."

   # Windows PowerShell
   $env:PYTHONPATH = "$env:PYTHONPATH;."
   ```

---

## 2. `CircularDependencyError: Circular dependency detected ...`

### Symptom
```text
CircularDependencyError: Circular dependency detected in pipeline DAG: A -> B -> C -> A
```

### Root Cause
Two or more steps have cyclic `upstream` dependencies, creating an infinite loop.

### Solution
Inspect the `upstream` arrays for the steps reported in the error message. Ensure all edges point in a single direction without looping back to an ancestor.

---

## 3. `MissingDependencyError: Step 'X' declares upstream dependency 'Y' ...`

### Symptom
```text
MissingDependencyError: Step 'model_evaluator' declares upstream dependency 'trainer_step', which does not exist in the recipe.
```

### Root Cause
Typo or mismatch between step names in the `steps` dictionary and the `upstream` list.

### Solution
Check the spelling of keys in the recipe. Note that step names are case-sensitive.

---

## 4. `RecipeValidationError: Step 'X' contains fields not supported in Recipe V1`

### Symptom
```text
RecipeValidationError: Step 'train' contains fields not supported in Recipe V1: ['env', 'memory'].
```

### Root Cause
Recipe contains V2/future fields (`env`, `stage`, `memory`, `cores`).

### Solution
Remove these infrastructure fields from your Recipe JSON. In V1, the Recipe must strictly contain `task` and `upstream`.

---

## 5. Corrupted Data or Unpredictable Results in Parallel Tasks

### Symptom
Parallel tasks `Task B` and `Task C` produce inconsistent results when reading data from `Task A`.

### Root Cause
One of the tasks is mutating the shared DataFrame or dictionary in place (e.g. `df.drop(columns=...)` with `inplace=True`).

### Solution
Never mutate shared input objects in place. Always make a copy if mutating:
```python
df = input_context.get_input("Task A", "dataframe").copy()
```
