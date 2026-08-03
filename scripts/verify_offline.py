"""Kiểm chứng ngoại tuyến toàn bộ hệ gợi ý và sinh báo cáo Markdown."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import _bootstrap  # noqa: F401

from src.config import (
    COURSES,
    HYBRID_AI_WEIGHT,
    HYBRID_EXPERT_WEIGHT,
    MAJORS,
    ROOT_DIR,
)
from src.data_loader import load_raw_data, pivot_student_scores
from src.default_rules import default_rules
from src.evaluation import (
    align_probabilities,
    classification_metrics,
    paired_stratified_bootstrap,
    per_class_metrics,
)
from src.expert_system import OPERATORS
from src.offline_verification import acceptance_gate, validate_raw_dataset
from src.rule_quality import calibrate_rules, stratified_rule_splits


def _rule_fires(rule: dict, scores: dict[str, float]) -> bool:
    results = [
        OPERATORS[condition["operator"]](
            scores.get(condition["course"], 0.0), condition["value"]
        )
        for condition in rule.get("conditions", [])
    ]
    return bool(results) and (any(results) if rule.get("logic") == "OR" else all(results))


def _selection_rank(rule: dict) -> tuple:
    specificity = sum(
        float(condition["value"])
        if condition["operator"] in (">", ">=")
        else 100 - float(condition["value"])
        for condition in rule.get("conditions", [])
    )
    return (
        int(rule.get("priority") or 0),
        len(rule.get("conditions", [])),
        specificity,
        float(rule.get("validation_precision") or 0),
        float(rule.get("weight") or 0),
    )


def expert_probabilities(frame, rules: list[dict], class_prior: np.ndarray):
    rows, evidence = [], []
    active_rules = [rule for rule in rules if rule.get("active")]
    for _, row in frame.iterrows():
        scores = {course: float(row[course]) for course in COURSES}
        matched = [rule for rule in active_rules if _rule_fires(rule, scores)]
        families: dict[tuple[str, str], list[dict]] = {}
        excluded = set()
        for rule in matched:
            if rule.get("action_type") == "exclude":
                excluded.add(rule["target_major"])
            else:
                key = (rule["target_major"], rule.get("rule_family") or rule["name"])
                families.setdefault(key, []).append(rule)
        vector = np.zeros(len(MAJORS), dtype=float)
        for family_rules in families.values():
            selected = max(family_rules, key=_selection_rank)
            vector[MAJORS.index(selected["target_major"])] += max(
                float(rule.get("weight") or 0) for rule in family_rules
            )
        for major in excluded:
            vector[MAJORS.index(major)] = 0.0
        has_evidence = vector.sum() > 0
        evidence.append(has_evidence)
        rows.append(vector / vector.sum() if has_evidence else class_prior.copy())
    return np.vstack(rows), np.asarray(evidence, dtype=bool)


def hybrid_probabilities(ai: np.ndarray, expert: np.ndarray, evidence: np.ndarray):
    combined, agreements = [], []
    for ai_row, expert_row, has_evidence in zip(ai, expert, evidence):
        agrees = bool(has_evidence and ai_row.argmax() == expert_row.argmax())
        agreements.append(agrees)
        if agrees:
            row = HYBRID_AI_WEIGHT * ai_row + HYBRID_EXPERT_WEIGHT * expert_row
            combined.append(row / row.sum())
        else:
            combined.append(ai_row.copy())
    return np.vstack(combined), np.asarray(agreements, dtype=bool)


def _percent(value: float) -> str:
    return f"{value * 100:.2f}%"


def _metric_table(results: dict[str, dict[str, dict[str, float]]], split: str) -> str:
    columns = [
        ("accuracy", "Accuracy"),
        ("balanced_accuracy", "Balanced Acc"),
        ("f1_macro", "Macro-F1"),
        ("top3_accuracy", "Top-3"),
        ("ndcg_at3", "NDCG@3"),
        ("mrr_at3", "MRR@3"),
        ("brier", "Brier"),
        ("log_loss", "Log loss"),
        ("ece", "ECE"),
    ]
    lines = [
        "| Phương pháp | " + " | ".join(label for _, label in columns) + " |",
        "|---|" + "---:|" * len(columns),
    ]
    for name, split_results in results.items():
        metrics = split_results[split]
        cells = []
        for key, _ in columns:
            cells.append(
                _percent(metrics[key])
                if key not in {"brier", "log_loss", "ece"}
                else f"{metrics[key]:.4f}"
            )
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _per_class_table(rows: list[dict]) -> str:
    lines = [
        "| Chuyên ngành | Support | Precision | Recall | F1 | Top-3 Recall |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['major']} | {row['support']} | {_percent(row['precision'])} | "
            f"{_percent(row['recall'])} | {_percent(row['f1'])} | "
            f"{_percent(row['top3_recall'])} |"
        )
    return "\n".join(lines)


def _rule_table(rules: list[dict]) -> str:
    lines = [
        "| Luật | Ngành | Val support | Val precision | Val lift | Test support | Test precision | Gap | Trạng thái |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for rule in rules:
        status = "BẬT" if rule.get("active") else "TẮT"
        lines.append(
            f"| {rule['name']} | {rule['target_major']} | "
            f"{rule['validation_support']} | {_percent(rule['validation_precision'])} | "
            f"{rule['validation_lift']:.2f} | {rule['test_support']} | "
            f"{_percent(rule['test_precision'])} | {_percent(rule['precision_gap'])} | {status} |"
        )
    return "\n".join(lines)


def _bootstrap_table(comparisons: dict[str, dict]) -> str:
    lines = [
        "| So sánh NDCG@3 | Delta TB | CI 95% | P(phương pháp trước tốt hơn) |",
        "|---|---:|---:|---:|",
    ]
    for label, result in comparisons.items():
        lines.append(
            f"| {label} | {result['delta_mean']:+.4f} | "
            f"[{result['ci95_lower']:+.4f}, {result['ci95_upper']:+.4f}] | "
            f"{_percent(result['probability_candidate_better'])} |"
        )
    return "\n".join(lines)


def _gate_table(gate: dict) -> str:
    lines = [
        "| Điều kiện | Kết quả | Ngưỡng | Đạt |",
        "|---|---:|---:|:---:|",
    ]
    for check in gate["checks"]:
        lines.append(
            f"| {check['name']} | {check['observed']} | {check['threshold']} | "
            f"{'Có' if check['passed'] else 'Không'} |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT_DIR / "docs" / "OFFLINE_VERIFICATION.md",
    )
    parser.add_argument("--bootstrap", type=int, default=5000)
    parser.add_argument("--random-state", type=int, default=42)
    args = parser.parse_args()

    raw = load_raw_data()
    data_report = validate_raw_dataset(raw)
    if not data_report.get("passed"):
        raise ValueError("Dữ liệu không đạt kiểm tra đầu vào: " + "; ".join(data_report["errors"]))
    wide = pivot_student_scores(raw).reset_index(drop=True)
    split_indices = stratified_rule_splits(wide, random_state=args.random_state)
    frames = {name: wide.iloc[indices].copy() for name, indices in split_indices.items()}

    rf_params = {
        "n_estimators": 200,
        "max_depth": 15,
        "min_samples_split": 5,
        "min_samples_leaf": 2,
        "max_features": "sqrt",
        "class_weight": "balanced",
        "random_state": args.random_state,
        "n_jobs": -1,
    }
    rf = RandomForestClassifier(**rf_params).fit(
        frames["train"][COURSES], frames["train"]["major"]
    )
    lr = make_pipeline(
        StandardScaler(),
        LogisticRegression(
            C=1.0,
            max_iter=3000,
            class_weight="balanced",
            random_state=args.random_state,
        ),
    ).fit(frames["train"][COURSES], frames["train"]["major"])

    calibrated_rules = calibrate_rules(
        default_rules(), frames["validation"], frames["test"]
    )
    train_counts = frames["train"]["major"].value_counts().reindex(MAJORS, fill_value=0)
    class_prior = train_counts.to_numpy(dtype=float) / len(frames["train"])
    matrices: dict[str, dict[str, np.ndarray]] = {
        name: {} for name in ("Random Forest", "Logistic Regression", "Hệ luật", "Hybrid")
    }
    coverage, agreement = {}, {}
    for split in ("validation", "test"):
        frame = frames[split]
        matrices["Random Forest"][split] = align_probabilities(
            rf.predict_proba(frame[COURSES]), rf.classes_, MAJORS
        )
        matrices["Logistic Regression"][split] = align_probabilities(
            lr.predict_proba(frame[COURSES]), lr.classes_, MAJORS
        )
        expert, evidence = expert_probabilities(frame, calibrated_rules, class_prior)
        matrices["Hệ luật"][split] = expert
        matrices["Hybrid"][split], agrees = hybrid_probabilities(
            matrices["Random Forest"][split], expert, evidence
        )
        coverage[split] = float(evidence.mean())
        agreement[split] = float(agrees.mean())

    results = {
        model: {
            split: classification_metrics(
                frames[split]["major"].to_numpy(), probabilities, MAJORS
            )
            for split, probabilities in split_matrices.items()
        }
        for model, split_matrices in matrices.items()
    }
    selected = max(
        ("Random Forest", "Hybrid"),
        key=lambda name: (
            results[name]["validation"]["ndcg_at3"],
            -results[name]["validation"]["brier"],
        ),
    )
    y_test = frames["test"]["major"].to_numpy()
    comparisons = {
        "Random Forest − Logistic Regression": paired_stratified_bootstrap(
            y_test,
            matrices["Random Forest"]["test"],
            matrices["Logistic Regression"]["test"],
            MAJORS,
            n_resamples=args.bootstrap,
            random_state=args.random_state,
        ),
        "Hybrid − Random Forest": paired_stratified_bootstrap(
            y_test,
            matrices["Hybrid"]["test"],
            matrices["Random Forest"]["test"],
            MAJORS,
            n_resamples=args.bootstrap,
            random_state=args.random_state + 1,
        ),
        "Hybrid − Logistic Regression": paired_stratified_bootstrap(
            y_test,
            matrices["Hybrid"]["test"],
            matrices["Logistic Regression"]["test"],
            MAJORS,
            n_resamples=args.bootstrap,
            random_state=args.random_state + 2,
        ),
    }
    selected_per_class = per_class_metrics(
        y_test, matrices[selected]["test"], MAJORS
    )
    selected_vs_lr = (
        comparisons["Random Forest − Logistic Regression"]
        if selected == "Random Forest"
        else comparisons["Hybrid − Logistic Regression"]
    )
    gate = acceptance_gate(
        data_report=data_report,
        validation_metrics=results[selected]["validation"],
        test_metrics=results[selected]["test"],
        per_class_test=selected_per_class,
        bootstrap_vs_baseline=selected_vs_lr,
        rules=calibrated_rules,
    )

    report = f"""# Báo cáo kiểm chứng ngoại tuyến

## Kết luận

**Trạng thái cổng bằng chứng học thuật: {gate['status']}**. Trạng thái này không phản ánh khả năng khởi chạy của phần mềm. Phương pháp ứng viên được chọn trên validation là **{selected}**. Test không dùng để chọn tham số RF/LR hoặc trọng số Hybrid; riêng hệ luật có dùng test để kiểm tra độ ổn định và tự tắt luật yếu theo tiêu chuẩn của dự án. Vì vậy kết quả Hybrid là kiểm định nội bộ, chưa phải ước lượng độc lập cuối cùng.

Đây là kiểm chứng kỹ thuật ngoại tuyến, không phải xác nhận của chuyên gia hay khảo sát người dùng. Nhãn hiện tại biểu diễn chuyên ngành đã có trong dữ liệu, không biểu diễn đầy đủ mức phù hợp 0–3 cho cả 7 ngành.

## Dữ liệu và thiết kế thí nghiệm

- {data_report['students']} sinh viên, {data_report['records']} bản ghi, {data_report['courses']} môn, 7 chuyên ngành.
- {data_report['complete_students']}/{data_report['students']} hồ sơ có đủ 14 môn; {data_report['duplicate_student_course']} cặp sinh viên-môn bị trùng; {data_report['invalid_scores']} điểm ngoài [0, 100].
- Split phân tầng 60/20/20: train {len(frames['train'])}, validation {len(frames['validation'])}, test {len(frames['test'])}; `random_state={args.random_state}`.
- Random Forest và Logistic Regression học từ train. Chọn giữa RF và Hybrid theo NDCG@3 validation, Brier dùng để phá hòa. Logistic Regression là baseline độc lập.
- Hệ luật dùng prior lớp từ train khi không có luật kích hoạt để các độ đo xác suất vẫn hợp lệ. Coverage luật: validation {_percent(coverage['validation'])}, test {_percent(coverage['test'])}; tỷ lệ luật đồng thuận Top-1 với RF: validation {_percent(agreement['validation'])}, test {_percent(agreement['test'])}.

## Kết quả validation

{_metric_table(results, 'validation')}

## Kết quả test giữ lại

{_metric_table(results, 'test')}

Accuracy/F1 đo Top-1; Top-3 đo ngành đúng có nằm trong ba gợi ý; NDCG@3 và MRR@3 thưởng ngành đúng đứng cao hơn. Brier, log loss và ECE càng thấp càng tốt.

## Kết quả theo từng chuyên ngành của {selected}

{_per_class_table(selected_per_class)}

## Bootstrap ghép cặp

Mỗi phép so sánh dùng đúng các hồ sơ test, lấy mẫu lại phân tầng {args.bootstrap} lần. Khoảng tin cậy chứa 0 nghĩa là chưa đủ bằng chứng về khác biệt.

{_bootstrap_table(comparisons)}

## Kiểm định hệ luật

Chuẩn bật luật: support validation và test >= 20; precision validation và test >= 60%; lift validation >= 1,5; chênh precision <= 15 điểm phần trăm. Luật không đạt tự động tắt trong phép đánh giá này.

{_rule_table(calibrated_rules)}

## Cổng chấp nhận

{_gate_table(gate)}

## Giới hạn và bước xác nhận còn thiếu

1. Chưa có bộ hồ sơ được ít nhất hai chuyên gia chấm độc lập theo thang 0–3 cho từng ngành.
2. Chưa đo độ đồng thuận giữa chuyên gia bằng weighted Cohen's kappa/Krippendorff's alpha.
3. Chưa có khảo sát sinh viên về mức hữu ích của Top-3 và lý do tư vấn.
4. Kết quả phản ánh tương quan trong dữ liệu lịch sử; không chứng minh điểm số gây ra sự phù hợp nghề nghiệp.
5. Khi có golden set 0–3, cần dùng NDCG@3 trên mức phù hợp đa ngành làm chỉ số chính và giữ nguyên test đó cho đúng một lần đánh giá cuối.
6. Do tiêu chuẩn luật hiện tại kiểm tra cả validation và test, cần thêm một external holdout mới trước khi tuyên bố khả năng khái quát hóa của Hybrid.
"""
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Report written: {args.output}")
    print(f"Selected={selected}; gate={gate['status']}")


if __name__ == "__main__":
    main()
