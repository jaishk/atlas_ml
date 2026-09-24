"""
Task: DefectPredictor - Generates defect predictions and confidence scores for coils.
"""

from typing import Any, Dict, List
import pandas as pd
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class DefectPredictor(BaseTask):
    """Fans in the trained model, feature attributions, and test set to produce scored coil inferences."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        model = input_context.get_input("decision_tree_trainer", "model")
        split_data = input_context.get_input("train_test_split")
        top_driver = input_context.get_input("shap_explainer", "top_risk_driver", "furnace_temp")

        if model is None or split_data is None:
            raise ValueError("Upstream model or data split missing in DefectPredictor.")

        X_test = split_data["X_test"]
        y_test = split_data["y_test"]

        # Run inference
        probs = model.predict_proba(X_test)[:, 1]
        preds = model.predict(X_test)

        scored_records: List[Dict[str, Any]] = []
        for idx, (idx_label, row) in enumerate(X_test.iterrows()):
            scored_records.append({
                "row_index": idx_label,
                "defect_probability": round(float(probs[idx]), 4),
                "predicted_defect": int(preds[idx]),
                "actual_defect": int(y_test.iloc[idx]),
                "top_risk_driver": top_driver,
            })

        predicted_defects = sum(preds)

        return {
            "scored_predictions": scored_records[:5],
            "total_coils_scored": len(scored_records),
            "predicted_defects_count": int(predicted_defects),
            "defect_rate_pct": round(float(predicted_defects / len(scored_records) * 100), 2),
        }
