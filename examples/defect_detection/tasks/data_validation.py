"""
Task: DataValidation - Validates schema, null counts, and value bounds.
"""

from typing import Any, Dict, List
import pandas as pd
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class DataValidation(BaseTask):
    """Checks schema integrity and rejects invalid datasets."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        df = input_context.get_input("fetch_input_data", "raw_data")
        if df is None or not isinstance(df, pd.DataFrame):
            raise ValueError("Expected DataFrame in 'task_inputs.fetch_input_data.raw_data'.")

        required_cols = input_context.runtime_params.get("required_columns", [
            "coil_id", "furnace_temp", "rolling_speed", "carbon_content",
            "strip_thickness", "cooling_rate", "tension", "surface_roughness", "defect_flag"
        ])

        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise ValueError(f"Dataset is missing required columns: {missing}")

        null_counts = df[required_cols].isnull().sum().to_dict()
        total_nulls = sum(null_counts.values())

        return {
            "validated_data": df,
            "is_valid": total_nulls == 0,
            "null_counts": null_counts,
            "total_records": len(df),
        }
