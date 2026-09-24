"""
Task: FetchInputData - Loads raw coil records from configured CSV path.
"""

import os
import pandas as pd
from typing import Any, Dict
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class FetchInputData(BaseTask):
    """Ingests raw manufacturing data from file path specified in runtime config."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        runtime_params = input_context.runtime_params
        input_path = runtime_params.get("input_data_path", "examples/defect_detection/data/synthetic_steel_coils.csv")

        if not os.path.exists(input_path):
            # Attempt relative to repository root if path not found
            alt_path = os.path.join(os.getcwd(), input_path)
            if os.path.exists(alt_path):
                input_path = alt_path
            else:
                raise FileNotFoundError(f"Input data file not found at: '{input_path}'")

        df = pd.read_csv(input_path)
        return {
            "raw_data": df,
            "row_count": len(df),
            "columns": list(df.columns),
            "file_source": input_path,
        }
