"""
Task: RuleGenerator - Extracts human-interpretable IF-THEN decision rules from the tree.
"""

from typing import Any, Dict, List
from sklearn.tree import _tree
from atlasml.core.context import TaskContext
from atlasml.core.task import BaseTask


class RuleGenerator(BaseTask):
    """Extracts propositional logic rules from the trained decision tree."""

    def execute(self, input_context: TaskContext) -> Dict[str, Any]:
        model = input_context.get_input("decision_tree_trainer", "model")
        split_data = input_context.get_input("train_test_split")

        if model is None or split_data is None:
            raise ValueError("Upstream model or feature list missing.")

        feature_names = split_data["feature_columns"]
        rules: List[str] = []

        tree_ = model.tree_
        feature_name = [
            feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!"
            for i in tree_.feature
        ]

        def recurse(node: int, current_rule: List[str]) -> None:
            if tree_.feature[node] != _tree.TREE_UNDEFINED:
                name = feature_name[node]
                threshold = tree_.threshold[node]
                # Left branch: <= threshold
                recurse(tree_.children_left[node], current_rule + [f"{name} <= {threshold:.2f}"])
                # Right branch: > threshold
                recurse(tree_.children_right[node], current_rule + [f"{name} > {threshold:.2f}"])
            else:
                value = tree_.value[node]
                predicted_class = int(value.argmax())
                clause = " AND ".join(current_rule) if current_rule else "TRUE"
                rules.append(f"IF {clause} THEN defect={predicted_class}")

        recurse(0, [])

        return {
            "extracted_rules": rules,
            "rule_count": len(rules),
        }
