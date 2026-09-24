# Steel Defect Detection Pipeline (AtlasML Example)

This reference example demonstrates a complete end-to-end Machine Learning pipeline built with **AtlasML**.

## Pipeline Architecture

The pipeline processes steel coil sensor measurements through 11 modular tasks:

```text
FetchInputData
       ↓
DataValidation
       ↓
DataPreparation
       ↓
FeatureSelection
       ↓
TrainTestSplit
       ↓
DecisionTreeTrainer
       ↓
   ┌───┼──────────────────┐
   ▼   ▼                  ▼
ModelEvaluator      RuleGenerator       SHAPExplainer
                           ↓                  │
                     RuleEvaluator            │
                           │                  │
                           └────────┬─────────┘
                                    ▼
                             DefectPredictor
```

## Running the Pipeline

### Via CLI

```bash
# Validate and view DAG Flowchart
atlasml validate \
    --recipe examples/defect_detection/recipes/defect_detection_parallel.json \
    --config examples/defect_detection/configs/plant_a_config.json

# Execute Pipeline
atlasml run \
    --recipe examples/defect_detection/recipes/defect_detection_parallel.json \
    --config examples/defect_detection/configs/plant_a_config.json
```

### Via Python API

```python
from atlasml.core.pipeline import Pipeline

pipeline = Pipeline.from_files(
    recipe_path="examples/defect_detection/recipes/defect_detection_parallel.json",
    config_path="examples/defect_detection/configs/plant_a_config.json"
)

# Mandatory DAG flowchart displays automatically upon build/validate
pipeline.validate()

# Run with 4 concurrent workers
result = pipeline.run(max_workers=4)
print(result.summary())
```
