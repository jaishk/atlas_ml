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
            candidates = [
                os.path.join(os.getcwd(), input_path),
                os.path.join(os.path.dirname(os.getcwd()), input_path),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", input_path)),
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", os.path.basename(input_path))),
            ]
            for cand in candidates:
                if os.path.exists(cand):
                    input_path = cand
                    break
            else:
                raise FileNotFoundError(f"Input data file not found at: '{input_path}' (searched candidates: {candidates})")

        df = pd.read_csv(input_path)
        return {
            "raw_data": df,
            "row_count": len(df),
            "columns": list(df.columns),
            "file_source": input_path,
        }
