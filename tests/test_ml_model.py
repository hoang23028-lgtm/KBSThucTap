import unittest

from src.config import COURSES
from src.ml_model import MajorClassifier


class ModelInputTests(unittest.TestCase):
    def test_rejects_missing_course(self):
        with self.assertRaisesRegex(ValueError, "Thiếu điểm"):
            MajorClassifier.validate_scores({COURSES[0]: 80})

    def test_rejects_out_of_range_and_non_finite_scores(self):
        scores = {course: 80 for course in COURSES}
        scores[COURSES[0]] = 101
        with self.assertRaisesRegex(ValueError, "0-100"):
            MajorClassifier.validate_scores(scores)

        scores[COURSES[0]] = float("nan")
        with self.assertRaisesRegex(ValueError, "0-100"):
            MajorClassifier.validate_scores(scores)


if __name__ == "__main__":
    unittest.main()
