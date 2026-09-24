"""
Task: DecisionTreeTrainer - Trains a DecisionTreeClassifier model on training split.
"""

from typing import Any, Dict
from sklearn.tree import DecisionTreeClassifier
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class DecisionTreeTrainer(BaseTask):
    """Fits a decision tree classifier with configurable hyperparameters."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        split_data = input_context.get_input("train_test_split")
        if not split_data:
            raise ValueError("Upstream 'train_test_split' outputs missing.")

        X_train = split_data["X_train"]
        y_train = split_data["y_train"]

        runtime = input_context.runtime_params
        max_depth = runtime.get("max_depth", 4)
        min_samples_split = runtime.get("min_samples_split", 2)
        criterion = runtime.get("criterion", "gini")

        clf = DecisionTreeClassifier(
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            criterion=criterion,
            random_state=42,
        )
        clf.fit(X_train, y_train)

        return {
            "model": clf,
            "max_depth": max_depth,
            "feature_importances": dict(zip(split_data["feature_columns"], clf.feature_importances_)),
            "classes": list(clf.classes_),
        }
