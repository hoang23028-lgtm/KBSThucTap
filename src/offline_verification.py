"""Kiểm tra dữ liệu và cổng chấp nhận cho kiểm chứng ngoại tuyến."""

from __future__ import annotations

import math

import pandas as pd

from src.config import COURSES, MAJORS


REQUIRED_COLUMNS = {"student_id", "course_name", "score", "major", "gpa"}


def validate_raw_dataset(raw: pd.DataFrame) -> dict:
    missing_columns = sorted(REQUIRED_COLUMNS - set(raw.columns))
    if missing_columns:
        return {
            "passed": False,
            "missing_columns": missing_columns,
            "errors": [f"Thiếu cột: {', '.join(missing_columns)}"],
        }

    known_courses = raw["course_name"].isin(COURSES)
    known_majors = raw["major"].isin(MAJORS)
    valid_scores = raw["score"].between(0, 100, inclusive="both")
    duplicate_rows = int(raw.duplicated(["student_id", "course_name"]).sum())
    student_courses = raw[known_courses].groupby("student_id")["course_name"].nunique()
    total_students = int(raw["student_id"].nunique())
    complete_students = int((student_courses == len(COURSES)).sum())
    completeness = complete_students / total_students if total_students else 0.0
    class_support = (
        raw[["student_id", "major"]]
        .drop_duplicates("student_id")["major"]
        .value_counts()
        .reindex(MAJORS, fill_value=0)
        .astype(int)
        .to_dict()
    )
    errors = []
    if duplicate_rows:
        errors.append(f"Có {duplicate_rows} cặp sinh viên-môn học trùng")
    if raw["score"].isna().any() or not valid_scores.fillna(False).all():
        errors.append("Có điểm thiếu hoặc nằm ngoài [0, 100]")
    if not known_courses.all():
        errors.append(f"Có {int((~known_courses).sum())} dòng môn học không hợp lệ")
    if not known_majors.all():
        errors.append(f"Có {int((~known_majors).sum())} dòng nhãn không hợp lệ")
    if completeness < 1.0:
        errors.append(
            f"Chỉ {complete_students}/{total_students} sinh viên có đủ {len(COURSES)} môn"
        )
    if any(value == 0 for value in class_support.values()):
        errors.append("Có chuyên ngành không có dữ liệu")

    return {
        "passed": not errors,
        "errors": errors,
        "records": int(len(raw)),
        "students": total_students,
        "courses": int(raw["course_name"].nunique()),
        "duplicate_student_course": duplicate_rows,
        "missing_scores": int(raw["score"].isna().sum()),
        "invalid_scores": int((~valid_scores.fillna(False)).sum()),
        "unknown_course_rows": int((~known_courses).sum()),
        "unknown_major_rows": int((~known_majors).sum()),
        "complete_students": complete_students,
        "completeness": float(completeness),
        "class_support": class_support,
    }


def acceptance_gate(
    *,
    data_report: dict,
    validation_metrics: dict[str, float],
    test_metrics: dict[str, float],
    per_class_test: list[dict],
    bootstrap_vs_baseline: dict[str, float | int],
    rules: list[dict],
) -> dict:
    """Cổng kỹ thuật bảo thủ; không thay thế đánh giá của chuyên gia/người dùng."""
    checks = [
        {
            "name": "Dữ liệu hợp lệ và đầy đủ",
            "passed": bool(data_report.get("passed")),
            "observed": f"{data_report.get('completeness', 0):.1%}",
            "threshold": "100% hồ sơ đủ 14 môn, không lỗi",
        },
        {
            "name": "Top-3 Accuracy trên test",
            "passed": test_metrics["top3_accuracy"] >= 0.75,
            "observed": f"{test_metrics['top3_accuracy']:.1%}",
            "threshold": ">= 75%",
        },
        {
            "name": "F1 macro trên test",
            "passed": test_metrics["f1_macro"] >= 0.50,
            "observed": f"{test_metrics['f1_macro']:.1%}",
            "threshold": ">= 50%",
        },
        {
            "name": "Recall Top-3 thấp nhất theo ngành",
            "passed": min(row["top3_recall"] for row in per_class_test) >= 0.50,
            "observed": f"{min(row['top3_recall'] for row in per_class_test):.1%}",
            "threshold": ">= 50%",
        },
        {
            "name": "Chênh lệch validation-test NDCG@3",
            "passed": abs(validation_metrics["ndcg_at3"] - test_metrics["ndcg_at3"])
            <= 0.05,
            "observed": f"{abs(validation_metrics['ndcg_at3'] - test_metrics['ndcg_at3']):.3f}",
            "threshold": "<= 0.05",
        },
        {
            "name": "Độ hiệu chỉnh hữu hạn",
            "passed": all(
                math.isfinite(test_metrics[key]) for key in ("brier", "log_loss", "ece")
            ),
            "observed": (
                f"Brier={test_metrics['brier']:.3f}; "
                f"Log loss={test_metrics['log_loss']:.3f}; ECE={test_metrics['ece']:.3f}"
            ),
            "threshold": "Các chỉ số hữu hạn",
        },
        {
            "name": "Không kém baseline có ý nghĩa",
            "passed": float(bootstrap_vs_baseline["ci95_lower"]) >= -0.01,
            "observed": (
                f"delta NDCG@3={bootstrap_vs_baseline['delta_mean']:+.3f}; "
                f"CI95% [{bootstrap_vs_baseline['ci95_lower']:+.3f}, "
                f"{bootstrap_vs_baseline['ci95_upper']:+.3f}]"
            ),
            "threshold": "Cận dưới CI95% >= -0.01",
        },
        {
            "name": "Luật bật đều đạt chuẩn",
            "passed": all(
                (not rule.get("active", False)) or rule.get("quality_passed", False)
                for rule in rules
            ),
            "observed": (
                f"{sum(bool(rule.get('active')) for rule in rules)}/{len(rules)} luật bật"
            ),
            "threshold": "Không bật luật chưa đạt chuẩn",
        },
    ]
    return {
        "status": "READY" if all(check["passed"] for check in checks) else "NOT_READY",
        "checks": checks,
        "scope": "offline_technical_validation",
        "limitations": [
            "Nhãn dữ liệu chỉ có một chuyên ngành, chưa phải chấm mức phù hợp 0-3.",
            "Chưa có chuyên gia độc lập và sinh viên đánh giá kết quả tư vấn.",
            "Kết quả không chứng minh quan hệ nhân quả giữa điểm môn học và độ phù hợp nghề nghiệp.",
        ],
    }
