# Steel Defect Detection End-to-End Reference Example

## 1. Domain Problem Context

In industrial hot-strip steel manufacturing, steel slabs are rolled into thin coils under extreme thermal and mechanical forces. Variations in **furnace temperature**, **rolling speed**, **cooling rate**, and **tension** can create metallurgical defects (cracks, edge tears, surface scales).

The goal of this example pipeline is to ingest sensor telemetry from rolling mills, train interpretable classification models, extract engineering rules, explain feature attributions with SHAP, and score incoming coils for quality assurance.

---

## 2. Dataset Schema (`synthetic_steel_coils.csv`)

| Column | Type | Physical Meaning | Example |
| :--- | :--- | :--- | :--- |
| `coil_id` | String | Unique serial identifier for each steel coil | `C-1001` |
| `furnace_temp` | Float | Reheating furnace temperature in degrees Celsius ($^\circ\text{C}$) | `1245.0` |
| `rolling_speed` | Float | Mill rolling speed in meters per second ($\text{m/s}$) | `18.5` |
| `carbon_content` | Float | Weight percentage of carbon ($\%$) | `0.48` |
| `strip_thickness` | Float | Final coil gauge thickness in millimeters ($\text{mm}$) | `3.10` |
| `cooling_rate` | Float | Laminar cooling bank temperature drop rate ($^\circ\text{C/s}$) | `65.0` |
| `tension` | Float | Inter-stand strip tension in kilonewtons ($\text{kN}$) | `240.5` |
| `surface_roughness` | Float | Surface roughness parameter $Ra$ ($\mu\text{m}$) | `3.8` |
| `defect_flag` | Integer | Binary ground truth ($0 = \text{Good}$, $1 = \text{Defective}$) | `1` |

---

## 3. The 11 Pipeline Tasks

```text
FetchInputData (Load CSV)
       ↓
DataValidation (Check required schema & nulls)
       ↓
DataPreparation (Clean & impute missing values)
       ↓
FeatureSelection (Separate features from target & coil_id)
       ↓
TrainTestSplit (Stratified 70/30 or 75/25 split)
       ↓
DecisionTreeTrainer (Fit DecisionTreeClassifier)
       │
   ┌───┼──────────────────────────────┐
   ▼   ▼                              ▼
ModelEvaluator (Metrics)    RuleGenerator (IF-THEN)    SHAPExplainer (Attributions)
                                      ↓                              │
                              RuleEvaluator (Coverage)               │
                                      │                              │
                                      └──────────────┬───────────────┘
                                                     ▼
                                            DefectPredictor (Scored Coils)
```

1. **`FetchInputData`**: Reads raw CSV from `runtime_params.input_data_path`.
2. **`DataValidation`**: Confirms all 9 sensor columns are present and checks for corrupt rows.
3. **`DataPreparation`**: Strips identifiers and cleans data without leaking test information.
4. **`FeatureSelection`**: Dynamically isolates features based on `global_variables.target`.
5. **`TrainTestSplit`**: Splits feature matrix into stratified train/test partitions.
6. **`DecisionTreeTrainer`**: Trains `DecisionTreeClassifier` with hyperparameters from `runtime_params`.
7. **`ModelEvaluator`**: Computes accuracy, precision, recall, F1, and confusion matrix on the test partition.
8. **`RuleGenerator`**: Traverses tree nodes to produce interpretable engineering rules (e.g. `IF furnace_temp > 1230 AND tension > 235 THEN defect=1`).
9. **`RuleEvaluator`**: Evaluates coverage and complexity of generated rules.
10. **`SHAPExplainer`**: Computes TreeExplainer feature attributions to rank risk drivers.
11. **`DefectPredictor`**: Fans in the trained tree and SHAP risk drivers to produce scored quality classifications with probability estimates.

---

## 4. Multi-Plant Configuration Reuse

The same structural recipe (`defect_detection_parallel.json`) is reused across two different manufacturing facilities:

* **Plant A (Gary Works)**: Configured with `max_depth: 3` and 70/30 split.
* **Plant B (Mon Valley Works)**: Configured with `max_depth: 5` and 75/25 split.

```bash
# Run Plant A
atlasml run -r examples/defect_detection/recipes/defect_detection_parallel.json -c examples/defect_detection/configs/plant_a_config.json

# Run Plant B
atlasml run -r examples/defect_detection/recipes/defect_detection_parallel.json -c examples/defect_detection/configs/plant_b_config.json
```
