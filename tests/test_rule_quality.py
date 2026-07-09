import unittest

import pandas as pd

from src.rule_quality import calibrated_weight, rule_metrics


class RuleQualityTests(unittest.TestCase):
    def test_smoothing_reduces_tiny_perfect_sample(self):
        frame = pd.DataFrame(
            {
                "major": ["A", "A", "B", "B", "B", "B"],
                "Course": [100, 0, 0, 0, 0, 0],
            }
        )
        rule = {
            "target_major": "A",
            "logic": "AND",
            "conditions": [
                {"course": "Course", "operator": ">=", "value": 90}
            ],
        }
        metrics = rule_metrics(rule, frame)
        self.assertEqual(metrics["precision"], 1)
        self.assertLess(metrics["smoothed_precision"], 1)

    def test_more_support_increases_weight_for_same_quality(self):
        base = 1 / 7
        low = {"smoothed_precision": 0.8, "support": 4}
        high = {"smoothed_precision": 0.8, "support": 40}
        low_weight, _ = calibrated_weight(low, base)
        high_weight, _ = calibrated_weight(high, base)
        self.assertGreater(high_weight, low_weight)


if __name__ == "__main__":
    unittest.main()
