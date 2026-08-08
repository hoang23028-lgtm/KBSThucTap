"""Kiểm chứng tham khảo theo thiết kế dự đoán ngành của University of Toronto."""

from __future__ import annotations

import argparse
from pathlib import Path

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

import _bootstrap  # noqa: F401

from src.config import COURSES, MAJORS, ROOT_DIR, random_forest_params
from src.data_loader import load_raw_data, pivot_student_scores
from src.evaluation import align_probabilities, classification_metrics
from src.rule_quality import stratified_rule_splits


FEATURE_STAGES = {
    "5 môn nền tảng": [
        "Algorithm and Programming",
        "Program Design Methods",
        "Discrete Mathematics",
        "Linear Algebra",
        "Calculus",
    ],
    "10 môn nền tảng và lõi": [
        "Algorithm and Programming",
        "Program Design Methods",
        "Discrete Mathematics",
        "Linear Algebra",
        "Calculus",
        "Basic Statistics",
        "Data Structures",
        "Operating System",
        "Object Oriented Programming",
        "Algorithm Design and Analysis",
    ],
    "14 môn đầy đủ": COURSES,
}


def _rf(random_state: int) -> RandomForestClassifier:
    return RandomForestClassifier(**random_forest_params(random_state))


def _metrics(model, frame, features: list[str]) -> dict[str, float]:
    probabilities = align_probabilities(
        model.predict_proba(frame[features]), model.classes_, MAJORS
    )
    return classification_metrics(frame["major"].to_numpy(), probabilities, MAJORS)


def _percent(value: float) -> str:
    return f"{value * 100:.2f}%".replace(".", ",")


def _result_table(results: dict) -> str:
    lines = [
        "| Đầu vào | Mô hình | Val Macro F1 | Test Accuracy | "
        "Test Balanced Acc | Test Macro F1 | Test Top-3 | Test Log loss |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for stage, models in results.items():
        for model_name, metrics in models.items():
            val = metrics["validation"]
            test = metrics["test"]
            lines.append(
                f"| {stage} | {model_name} | {_percent(val['f1_macro'])} | "
                f"{_percent(test['accuracy'])} | "
                f"{_percent(test['balanced_accuracy'])} | "
                f"{_percent(test['f1_macro'])} | "
                f"{_percent(test['top3_accuracy'])} | {test['log_loss']:.4f} |"
            )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT_DIR / "docs" / "TORONTO_METHOD_REFERENCE.md",
    )
    parser.add_argument("--random-state", type=int, default=42)
    args = parser.parse_args()

    wide = pivot_student_scores(load_raw_data()).reset_index(drop=True)
    split_indices = stratified_rule_splits(wide, random_state=args.random_state)
    frames = {
        name: wide.iloc[indices].copy()
        for name, indices in split_indices.items()
    }

    results = {}
    full_model = None
    for stage, features in FEATURE_STAGES.items():
        train = frames["train"]
        baseline = DummyClassifier(strategy="prior").fit(
            train[features], train["major"]
        )
        model = _rf(args.random_state).fit(train[features], train["major"])
        results[stage] = {
            "Baseline theo tỷ lệ lớp": {
                split: _metrics(baseline, frames[split], features)
                for split in ("validation", "test")
            },
            "Random Forest": {
                split: _metrics(model, frames[split], features)
                for split in ("validation", "test")
            },
        }
        if features == COURSES:
            full_model = model

    assert full_model is not None
    importance = permutation_importance(
        full_model,
        frames["validation"][COURSES],
        frames["validation"]["major"],
        scoring="f1_macro",
        n_repeats=30,
        random_state=args.random_state,
        n_jobs=-1,
    )
    importance_rows = sorted(
        zip(COURSES, importance.importances_mean, importance.importances_std),
        key=lambda item: item[1],
        reverse=True,
    )
    importance_table = "\n".join(
        [
            "| Môn học | Giảm Macro F1 trung bình | Độ lệch chuẩn |",
            "|---|---:|---:|",
            *[
                f"| {course} | {mean:.4f} | {std:.4f} |"
                for course, mean, std in importance_rows
            ],
        ]
    )

    five_test = results["5 môn nền tảng"]["Random Forest"]["test"]
    full_validation = results["14 môn đầy đủ"]["Random Forest"]["validation"]
    full_test = results["14 môn đầy đủ"]["Random Forest"]["test"]
    report = f"""# Kiểm chứng tham khảo theo phương pháp University of Toronto

## Mục đích

Áp dụng thiết kế của nghiên cứu *Predicting University Students' Academic Success and Major using Random Forests* để kiểm tra mức thông tin của điểm học phần trong bài toán dự đoán chuyên ngành. Dự án chỉ tham khảo phương pháp; không sử dụng dữ liệu University of Toronto.

- Bài báo: https://arxiv.org/abs/1802.03418
- Dữ liệu đánh giá: {len(wide)} sinh viên, 14 môn, 7 chuyên ngành của dự án.
- Split theo sinh viên, phân tầng `60/20/20`: train {len(frames['train'])}, validation {len(frames['validation'])}, test {len(frames['test'])}.
- `random_state = {args.random_state}`.
- Test được giữ nguyên cho mọi nhóm đặc trưng và không dùng để huấn luyện.

## Nhóm đặc trưng

1. **5 môn nền tảng:** lập trình, phương pháp thiết kế chương trình, toán rời rạc, đại số tuyến tính và giải tích.
2. **10 môn nền tảng và lõi:** nhóm 5 môn trên, cộng thống kê, cấu trúc dữ liệu, hệ điều hành, lập trình hướng đối tượng và phân tích thuật toán.
3. **14 môn đầy đủ:** toàn bộ đầu vào hiện tại.

Các nhóm này là phép mô phỏng mức thông tin tăng dần. Bộ dữ liệu không có học kỳ của từng môn nên không được diễn giải 5/10/14 môn là ba mốc thời gian thực tế.

## Kết quả

{_result_table(results)}

Khi tăng từ 5 lên 14 môn, Macro F1 test thay đổi từ {_percent(five_test['f1_macro'])} lên {_percent(full_test['f1_macro'])}. Với 14 môn, chênh Macro F1 giữa validation và test là {_percent(abs(full_validation['f1_macro'] - full_test['f1_macro']))}.

## Tầm quan trọng hoán vị trên validation

Mỗi môn được xáo trộn 30 lần trên validation. Giá trị dương cho biết Macro F1 giảm khi mất thông tin của môn đó. Đây là quan hệ dự báo, không phải quan hệ nhân quả.

{importance_table}

## Diễn giải

- Kết quả cao cho thấy nhãn chuyên ngành trong bộ dữ liệu hiện tại có quan hệ rất mạnh với điểm môn học.
- Kết quả không chứng minh điểm số gây ra sự phù hợp với ngành và không thay thế đánh giá chuyên gia.
- Nếu 5 môn đã cho kết quả gần bằng 14 môn, cần kiểm tra nguy cơ nhãn được tạo trực tiếp hoặc gián tiếp từ điểm số.
- Do toàn bộ sinh viên có cùng tiền tố khóa `ST16`, chưa thể thực hiện kiểm định theo khóa nhập học như nghiên cứu Toronto.
- Muốn xác nhận khả năng khái quát hóa cần một khóa sinh viên hoặc một trường độc lập có cùng 14 môn và 7 nhãn.

## Cách chạy lại

```powershell
python scripts/verify_toronto_method.py
```
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Report written: {args.output}")


if __name__ == "__main__":
    main()
