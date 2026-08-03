import numpy as np
import pandas as pd

from src.config import COURSES, MAJORS
from src.offline_verification import acceptance_gate, validate_raw_dataset


def _valid_raw():
    rows = []
    for student_index, major in enumerate(MAJORS):
        for course in COURSES:
            rows.append(
                {
                    "student_id": f"S{student_index}",
                    "course_name": course,
                    "score": 80.0,
                    "major": major,
                    "gpa": 8.0,
                }
            )
    return pd.DataFrame(rows)


def test_validate_raw_dataset_accepts_complete_data():
    report = validate_raw_dataset(_valid_raw())
    assert report["passed"]
    assert report["completeness"] == 1.0


def test_validate_raw_dataset_rejects_duplicate_and_invalid_score():
    raw = _valid_raw()
    raw.loc[0, "score"] = np.nan
    raw = pd.concat([raw, raw.iloc[[1]]], ignore_index=True)
    report = validate_raw_dataset(raw)
    assert not report["passed"]
    assert report["duplicate_student_course"] == 1


def test_acceptance_gate_reports_not_ready_when_ci_is_too_low():
    metrics = {
        "top3_accuracy": 0.9,
        "f1_macro": 0.7,
        "ndcg_at3": 0.8,
        "brier": 0.2,
        "log_loss": 0.4,
        "ece": 0.1,
    }
    gate = acceptance_gate(
        data_report={"passed": True, "completeness": 1.0},
        validation_metrics=metrics,
        test_metrics=metrics,
        per_class_test=[{"top3_recall": 0.8}],
        bootstrap_vs_baseline={
            "delta_mean": -0.02,
            "ci95_lower": -0.05,
            "ci95_upper": 0.01,
        },
        rules=[{"active": False, "quality_passed": False}],
    )
    assert gate["status"] == "NOT_READY"
