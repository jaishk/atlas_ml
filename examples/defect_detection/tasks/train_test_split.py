"""
Task: TrainTestSplit - Partitions dataset into train and test splits.
"""

from typing import Any, Dict
import pandas as pd
from sklearn.model_selection import train_test_split
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class TrainTestSplit(BaseTask):
    """Splits selected features and labels into training and evaluation partitions."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        upstream = input_context.get_input("feature_selection")
        if not upstream:
            raise ValueError("Upstream 'feature_selection' outputs missing.")

        df: pd.DataFrame = upstream["dataset"]
        feature_cols = upstream["feature_columns"]
        target_col = upstream["target_column"]

        runtime = input_context.runtime_params
        test_size = float(runtime.get("test_size", 0.3))
        random_seed = int(runtime.get("random_seed", 42))

        X = df[feature_cols]
        y = df[target_col]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_seed, stratify=y
        )

        return {
            "X_train": X_train,
            "X_test": X_test,
            "y_train": y_train,
            "y_test": y_test,
            "feature_columns": feature_cols,
            "target_column": target_col,
            "train_size": len(X_train),
            "test_size": len(X_test),
        }
