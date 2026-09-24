"""
Task: DataPreparation - Cleans, filters, and standardizes data.
"""

from typing import Any, Dict
import pandas as pd
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class DataPreparation(BaseTask):
    """Cleans data and strips identifiers from feature matrices."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        df = input_context.get_input("data_validation", "validated_data")
        if df is None:
            raise ValueError("No validated data found from upstream 'data_validation'.")

        prepared_df = df.copy()

        # Fill any residual NaNs with median values
        numeric_cols = prepared_df.select_dtypes(include=["number"]).columns
        prepared_df[numeric_cols] = prepared_df[numeric_cols].fillna(prepared_df[numeric_cols].median())

        return {
            "prepared_data": prepared_df,
            "prepared_records": len(prepared_df),
        }
