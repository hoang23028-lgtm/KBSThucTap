import unittest
from unittest.mock import patch

from src.cache import prediction_cache
from src.config import COURSES, HYBRID_AI_WEIGHT, HYBRID_EXPERT_WEIGHT, MAJORS
from src.hybrid_engine import HybridRecommendationEngine


class FakeClassifier:
    feature_importance = {course: 1 / len(COURSES) for course in COURSES}

    def predict_proba(self, scores):
        return {
            major: (0.7 if index == 0 else 0.3 / (len(MAJORS) - 1))
            for index, major in enumerate(MAJORS)
        }

    def get_top_features(self, scores, top_n=3):
        return [(course, scores[course], self.feature_importance[course]) for course in COURSES[:top_n]]

    def get_input_warnings(self, scores):
        return []


class FakeExpert:
    def infer(self, scores):
        proba = {major: 0.0 for major in MAJORS}
        proba[MAJORS[1]] = 1.0
        return proba, [
            {
                "rule_id": 1,
                "name": "Disagree",
                "description": "",
                "action_type": "boost",
                "target_major": MAJORS[1],
                "weight": 0.2,
            }
        ]


class AgreeingExpert:
    def infer(self, scores):
        proba = {major: 0.0 for major in MAJORS}
        proba[MAJORS[0]] = 0.8
        proba[MAJORS[1]] = 0.2
        return proba, []


class FakeHistory:
    def __init__(self):
        self.rows = []

    def insert(self, row):
        self.rows.append(row)

    def all(self, limit=None):
        return self.rows[-limit:] if limit else self.rows


class HybridEngineTests(unittest.TestCase):
    def setUp(self):
        prediction_cache.clear()
        self.history = FakeHistory()
        with patch("src.hybrid_engine.open_db", return_value=self.history):
            self.engine = HybridRecommendationEngine(
                classifier=FakeClassifier(), expert=FakeExpert()
            )
        self.scores = {course: 75 for course in COURSES}

    def test_disagreeing_expert_does_not_override_ai(self):
        result = self.engine.recommend(self.scores, save_history=False)
        self.assertEqual(result["recommended_major"], MAJORS[0])
        self.assertEqual(len(result["top_recommendations"]), 3)
        self.assertEqual(
            [item["rank"] for item in result["top_recommendations"]], [1, 2, 3]
        )
        self.assertEqual(result["top_recommendations"][0]["major"], MAJORS[0])
        self.assertEqual(result["evidence_status"], "weak")
        self.assertEqual(
            [item["final_score"] for item in result["top_recommendations"]],
            sorted(
                [item["final_score"] for item in result["top_recommendations"]],
                reverse=True,
            ),
        )
        self.assertFalse(result["expert_applied"])
        for major in MAJORS:
            self.assertAlmostEqual(
                result["final_proba"][major], result["ai_proba"][major], places=4
            )

    def test_cache_hit_still_saves_requested_history(self):
        self.engine.recommend(self.scores, student_id="A", save_history=True)
        self.engine.recommend(self.scores, student_id="B", save_history=True)
        self.assertEqual([row["student_id"] for row in self.history.rows], ["A", "B"])

    def test_agreement_uses_configured_optimal_weights(self):
        with patch("src.hybrid_engine.open_db", return_value=self.history):
            engine = HybridRecommendationEngine(
                classifier=FakeClassifier(), expert=AgreeingExpert()
            )

        result = engine.recommend(self.scores, save_history=False)
        expected_top = HYBRID_AI_WEIGHT * 0.7 + HYBRID_EXPERT_WEIGHT * 0.8
        self.assertTrue(result["expert_applied"])
        self.assertEqual(result["evidence_status"], "moderate")
        self.assertAlmostEqual(result["final_proba"][MAJORS[0]], expected_top, places=4)
        self.assertEqual(HYBRID_AI_WEIGHT, 0.4)
        self.assertEqual(HYBRID_EXPERT_WEIGHT, 0.6)


if __name__ == "__main__":
    unittest.main()
