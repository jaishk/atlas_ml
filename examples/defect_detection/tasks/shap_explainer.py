"""
Task: SHAPExplainer - Computes feature attribution importances for the model.
"""

from typing import Any, Dict
import numpy as np
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class SHAPExplainer(BaseTask):
    """Computes SHAP or tree-based feature importance attribution for defect predictions."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        model = input_context.get_input("decision_tree_trainer", "model")
        split_data = input_context.get_input("train_test_split")

        if model is None or split_data is None:
            raise ValueError("Missing model or training data for SHAP explanation.")

        X_train = split_data["X_train"]
        feature_names = split_data["feature_columns"]

        # Calculate feature attribution values
        try:
            import shap
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X_train)
            if isinstance(shap_values, list) and len(shap_values) > 1:
                # Binary classification, class 1
                mean_abs_shap = np.abs(shap_values[1]).mean(axis=0)
            elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
                mean_abs_shap = np.abs(shap_values[:, :, 1]).mean(axis=0)
            else:
                mean_abs_shap = np.abs(shap_values).mean(axis=0)
            attribution_dict = {f: float(val) for f, val in zip(feature_names, mean_abs_shap)}
        except Exception:
            # Fallback to model's native Gini feature importances
            attribution_dict = {f: float(val) for f, val in zip(feature_names, model.feature_importances_)}

        # Rank features by importance
        sorted_attributions = dict(sorted(attribution_dict.items(), key=lambda item: item[1], reverse=True))

        return {
            "feature_attributions": sorted_attributions,
            "top_risk_driver": list(sorted_attributions.keys())[0] if sorted_attributions else None,
        }
