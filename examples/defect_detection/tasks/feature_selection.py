"""
Task: FeatureSelection - Selects target feature subset and target label column.
"""

from typing import Any, Dict, List
import pandas as pd
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class FeatureSelection(BaseTask):
    """Isolates numerical feature columns from IDs and target labels."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        df = input_context.get_input("data_preparation", "prepared_data")
        if df is None:
            raise ValueError("No prepared data found from upstream 'data_preparation'.")

        target_col = input_context.configs.get("params", {}).get("global_variables", {}).get("target", "defect_flag")
        id_col = input_context.configs.get("params", {}).get("global_variables", {}).get("item_id", "coil_id")

        feature_cols: List[str] = [
            c for c in df.columns
            if c not in (target_col, id_col) and pd.api.types.is_numeric_dtype(df[c])
        ]

        return {
            "feature_columns": feature_cols,
            "target_column": target_col,
            "dataset": df,
        }
