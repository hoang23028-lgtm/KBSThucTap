import tempfile
import unittest
from pathlib import Path

from src.config import COURSES, MAJORS
from src.expert_system import ExpertSystem
from src.rule_utils import parse_conditions


class ExpertSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "rules.db"
        self.expert = ExpertSystem(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_reads_legacy_double_encoded_conditions(self):
        raw = '"[{\\"course\\": \\"Calculus\\", \\"operator\\": \\">=\\", \\"value\\": 90}]"'
        conditions = parse_conditions(raw)
        self.assertEqual(conditions[0]["course"], "Calculus")

    def test_seeded_rules_include_validation_metadata(self):
        rules = self.expert.get_all_rules()

        self.assertTrue(rules)
        for rule in rules:
            self.assertIsNotNone(rule["validation_support"])
            self.assertIsNotNone(rule["validation_precision"])
            self.assertIsNotNone(rule["validation_lift"])
            self.assertIsNotNone(rule["precision_gap"])

    def test_validation_rejects_missing_scores_schema(self):
        rule = {
            "name": "Invalid",
            "conditions": [
                {"course": "Unknown", "operator": ">=", "value": 101}
            ],
            "logic": "AND",
            "action_type": "boost",
            "target_major": MAJORS[0],
            "weight": 0.1,
        }
        ok, _ = self.expert.validate_rule(rule)
        self.assertFalse(ok)

    def test_exclude_is_applied_after_boost_regardless_of_order(self):
        self.expert.db.truncate()
        base = {
            "description": "",
            "conditions": [
                {"course": COURSES[0], "operator": ">=", "value": 50}
            ],
            "logic": "AND",
            "target_major": MAJORS[0],
            "active": True,
        }
        self.expert.db.insert(
            {**base, "name": "Exclude first", "action_type": "exclude", "weight": 0}
        )
        self.expert.db.insert(
            {**base, "name": "Boost second", "action_type": "boost", "weight": 0.5}
        )
        self.expert._load_rules_to_cache()

        scores = {course: 75 for course in COURSES}
        proba, fired = self.expert.infer(scores)

        self.assertEqual(len(fired), 2)
        self.assertEqual(proba[MAJORS[0]], 0)

    def test_no_matching_rule_returns_no_expert_evidence(self):
        scores = {course: 0 for course in COURSES}
        proba, fired = self.expert.infer(scores)
        self.assertFalse(fired)
        self.assertEqual(sum(proba.values()), 0)

    def test_only_most_specific_rule_in_family_contributes(self):
        self.expert.db.truncate()
        common = {
            "description": "",
            "logic": "AND",
            "action_type": "boost",
            "target_major": MAJORS[0],
            "weight": 0.1,
            "active": True,
            "rule_family": "DS_TEST",
        }
        self.expert.db.insert(
            {
                **common,
                "name": "Broad",
                "weight": 0.2,
                "conditions": [
                    {"course": COURSES[0], "operator": ">=", "value": 50}
                ],
            }
        )
        self.expert.db.insert(
            {
                **common,
                "name": "Specific",
                "conditions": [
                    {"course": COURSES[0], "operator": ">=", "value": 50},
                    {"course": COURSES[1], "operator": ">=", "value": 50},
                ],
            }
        )
        self.expert._load_rules_to_cache()

        _, fired = self.expert.infer({course: 75 for course in COURSES})

        self.assertEqual([rule["name"] for rule in fired], ["Specific"])
        self.assertEqual(fired[0]["weight"], 0.2)

    def test_stricter_threshold_wins_when_condition_count_is_equal(self):
        self.expert.db.truncate()
        common = {
            "description": "",
            "logic": "AND",
            "action_type": "boost",
            "target_major": MAJORS[0],
            "weight": 0.1,
            "active": True,
            "rule_family": "THRESHOLD_TEST",
        }
        for name, threshold in (("Broad", 80), ("Strict", 90)):
            self.expert.db.insert(
                {
                    **common,
                    "name": name,
                    "conditions": [
                        {
                            "course": COURSES[0],
                            "operator": ">=",
                            "value": threshold,
                        }
                    ],
                }
            )
        self.expert._load_rules_to_cache()

        _, fired = self.expert.infer({course: 95 for course in COURSES})

        self.assertEqual([rule["name"] for rule in fired], ["Strict"])

    def test_priority_overrides_automatic_specificity(self):
        self.expert.db.truncate()
        common = {
            "description": "",
            "logic": "AND",
            "action_type": "boost",
            "target_major": MAJORS[0],
            "weight": 0.1,
            "active": True,
            "rule_family": "PRIORITY_TEST",
        }
        self.expert.db.insert(
            {
                **common,
                "name": "Automatic strict",
                "priority": 0,
                "conditions": [
                    {"course": COURSES[0], "operator": ">=", "value": 90}
                ],
            }
        )
        self.expert.db.insert(
            {
                **common,
                "name": "Competition",
                "priority": 10,
                "conditions": [
                    {"course": COURSES[0], "operator": ">=", "value": 80}
                ],
            }
        )
        self.expert._load_rules_to_cache()

        _, fired = self.expert.infer({course: 95 for course in COURSES})

        self.assertEqual([rule["name"] for rule in fired], ["Competition"])


if __name__ == "__main__":
    unittest.main()
