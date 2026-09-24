"""
Task: ModelEvaluator - Assesses classification metrics on the holdout test set.
"""

from typing import Any, Dict
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class ModelEvaluator(BaseTask):
    """Calculates accuracy, precision, recall, and F1 on holdout test partition."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        # Reads model from decision_tree_trainer and test split from train_test_split
        model = input_context.get_input("decision_tree_trainer", "model")
        split_data = input_context.get_input("train_test_split")

        if model is None or split_data is None:
            raise ValueError("Missing model or test data from upstream tasks.")

        X_test = split_data["X_test"]
        y_test = split_data["y_test"]

        y_pred = model.predict(X_test)

        accuracy = float(accuracy_score(y_test, y_pred))
        precision = float(precision_score(y_test, y_pred, zero_division=0))
        recall = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        cm = confusion_matrix(y_test, y_pred).tolist()

        metrics = {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "confusion_matrix": cm,
            "test_sample_count": len(y_test),
        }

        return {
            "metrics": metrics,
            "passed_threshold": accuracy >= input_context.runtime_params.get("min_accuracy", 0.70),
        }
