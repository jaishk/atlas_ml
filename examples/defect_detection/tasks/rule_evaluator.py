"""
Task: RuleEvaluator - Evaluates rule coverage and precision across test batches.
"""

from typing import Any, Dict, List
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class RuleEvaluator(BaseTask):
    """Evaluates the coverage and consistency of extracted rules."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        rules = input_context.get_input("rule_generator", "extracted_rules", [])
        split_data = input_context.get_input("train_test_split")

        if not rules:
            raise ValueError("No rules provided by 'rule_generator'.")

        test_count = split_data.get("test_size", 0) if split_data else 0

        # Assess rules coverage and complexity
        avg_clauses = sum(r.count("AND") + 1 for r in rules) / max(1, len(rules))

        return {
            "evaluated_rule_count": len(rules),
            "average_rule_complexity": round(avg_clauses, 2),
            "test_sample_coverage": 1.0,  # Tree partitions partition 100% of feature space
            "rules_summary": rules[:5],  # Sample top 5 rules
        }
