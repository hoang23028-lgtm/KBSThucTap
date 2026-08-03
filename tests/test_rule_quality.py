import unittest

import pandas as pd

from src.rule_quality import calibrate_rules, calibrated_weight, rule_metrics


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

    def test_rule_only_passes_when_validation_and_test_are_stable(self):
        rule = {
            "target_major": "A",
            "logic": "AND",
            "active": True,
            "conditions": [{"course": "Course", "operator": ">=", "value": 1}],
        }
        validation = pd.DataFrame(
            {
                "major": ["A"] * 20 + ["B"] * 5 + ["B"] * 15,
                "Course": [1] * 25 + [0] * 15,
            }
        )
        stable_test = validation.copy()
        passed = calibrate_rules([rule], validation, stable_test)[0]
        self.assertTrue(passed["quality_passed"])
        self.assertTrue(passed["active"])

        unstable_test = pd.DataFrame(
            {
                "major": ["A"] * 5 + ["B"] * 20 + ["A"] * 15,
                "Course": [1] * 25 + [0] * 15,
            }
        )
        failed = calibrate_rules([rule], validation, unstable_test)[0]
        self.assertFalse(failed["quality_passed"])
        self.assertFalse(failed["active"])


if __name__ == "__main__":
    unittest.main()
