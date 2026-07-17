"""Đánh giá tỷ lệ AI/hệ chuyên gia trên validation và test tách biệt."""

from __future__ import annotations

import argparse
from dataclasses import dataclass

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

import _bootstrap  # noqa: F401

from src.config import COURSES, MAJORS, MODELS_DIR
from src.data_loader import load_raw_data, pivot_student_scores
from src.expert_system import ExpertSystem
from src.rule_quality import stratified_rule_splits


DEFAULT_EXPERT_WEIGHTS = tuple(index / 20 for index in range(21))


@dataclass(frozen=True)
class Evaluation:
    split: str
    expert_weight: float
    accuracy: float
    f1_macro: float
    log_loss: float
    brier_multiclass: float
    top3_accuracy: float
    expert_coverage: float
    agreement_rate: float


def parse_weights(value: str) -> tuple[float, ...]:
    weights = tuple(float(item.strip()) for item in value.split(","))
    if not weights or any(weight < 0 or weight > 1 for weight in weights):
        raise argparse.ArgumentTypeError("Trọng số chuyên gia phải nằm trong [0, 1]")
    return weights


def combine_scores(
    ai_scores: np.ndarray,
    expert_scores: np.ndarray,
    expert_weight: float,
) -> tuple[np.ndarray, bool]:
    """Chỉ trộn khi hệ chuyên gia có bằng chứng và đồng thuận với AI."""
    has_evidence = bool(expert_scores.sum() > 0)
    agrees = has_evidence and int(expert_scores.argmax()) == int(ai_scores.argmax())
    if not agrees or expert_weight == 0:
        return ai_scores.copy(), agrees

    ai_weight = 1.0 - expert_weight
    combined = ai_weight * ai_scores + expert_weight * expert_scores
    total = combined.sum()
    return (combined / total if total else ai_scores.copy()), agrees


def expert_matrix(expert: ExpertSystem, frame) -> tuple[np.ndarray, np.ndarray]:
    rows = []
    coverage = []
    for _, row in frame.iterrows():
        scores = {course: float(row[course]) for course in COURSES}
        probabilities, _ = expert.infer(scores)
        vector = np.array([probabilities.get(major, 0.0) for major in MAJORS], dtype=float)
        rows.append(vector)
        coverage.append(vector.sum() > 0)
    return np.vstack(rows), np.asarray(coverage, dtype=bool)


def multiclass_brier(y_true: np.ndarray, probabilities: np.ndarray) -> float:
    label_to_index = {label: index for index, label in enumerate(MAJORS)}
    one_hot = np.zeros_like(probabilities)
    for row_index, label in enumerate(y_true):
        one_hot[row_index, label_to_index[label]] = 1.0
    return float(np.mean(np.sum((probabilities - one_hot) ** 2, axis=1)))


def multiclass_log_loss(y_true: np.ndarray, probabilities: np.ndarray) -> float:
    """Log loss với thứ tự cột cố định theo MAJORS."""
    label_to_index = {label: index for index, label in enumerate(MAJORS)}
    true_columns = np.asarray([label_to_index[label] for label in y_true])
    true_scores = probabilities[np.arange(len(y_true)), true_columns]
    epsilon = np.finfo(float).eps
    return float(-np.mean(np.log(np.clip(true_scores, epsilon, 1 - epsilon))))


def evaluate(
    split_name: str,
    y_true: np.ndarray,
    ai_probabilities: np.ndarray,
    expert_probabilities: np.ndarray,
    coverage: np.ndarray,
    expert_weight: float,
) -> Evaluation:
    combined_rows = []
    agreements = []
    for ai_scores, expert_scores in zip(ai_probabilities, expert_probabilities):
        combined, agrees = combine_scores(ai_scores, expert_scores, expert_weight)
        combined_rows.append(combined)
        agreements.append(agrees)

    combined = np.vstack(combined_rows)
    predictions = np.asarray([MAJORS[index] for index in combined.argmax(axis=1)])
    top3 = np.argsort(combined, axis=1)[:, -3:]
    label_to_index = {label: index for index, label in enumerate(MAJORS)}
    top3_hits = [label_to_index[label] in indices for label, indices in zip(y_true, top3)]

    return Evaluation(
        split=split_name,
        expert_weight=expert_weight,
        accuracy=float(accuracy_score(y_true, predictions)),
        f1_macro=float(f1_score(y_true, predictions, labels=MAJORS, average="macro")),
        log_loss=multiclass_log_loss(y_true, combined),
        brier_multiclass=multiclass_brier(y_true, combined),
        top3_accuracy=float(np.mean(top3_hits)),
        expert_coverage=float(np.mean(coverage)),
        agreement_rate=float(np.mean(agreements)),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--expert-weights",
        type=parse_weights,
        default=DEFAULT_EXPERT_WEIGHTS,
        help="Danh sách trọng số chuyên gia, ví dụ 0,0.1,0.2,0.3,0.4",
    )
    parser.add_argument("--random-state", type=int, default=42)
    args = parser.parse_args()

    wide = pivot_student_scores(load_raw_data()).reset_index(drop=True)
    splits = stratified_rule_splits(wide, random_state=args.random_state)
    train = wide.iloc[splits["train"]]
    validation = wide.iloc[splits["validation"]]
    test = wide.iloc[splits["test"]]

    model_path = MODELS_DIR / "random_forest.joblib"
    if not model_path.exists():
        raise FileNotFoundError("Chưa có models/random_forest.joblib. Chạy scripts/train.py trước.")
    payload = joblib.load(model_path)
    best_params = dict(payload.get("best_params") or {})
    if not best_params:
        raise RuntimeError("Model artifact không có best_params")

    classifier = RandomForestClassifier(
        **best_params,
        random_state=args.random_state,
        n_jobs=-1,
    )
    classifier.fit(train[COURSES], train["major"])

    expert = ExpertSystem()
    results: dict[tuple[str, float], Evaluation] = {}
    for split_name, frame in (("validation", validation), ("test", test)):
        raw_ai = classifier.predict_proba(frame[COURSES])
        class_to_column = {label: index for index, label in enumerate(classifier.classes_)}
        ai_probabilities = np.column_stack(
            [raw_ai[:, class_to_column[major]] for major in MAJORS]
        )
        expert_probabilities, coverage = expert_matrix(expert, frame)
        y_true = frame["major"].to_numpy()

        for expert_weight in args.expert_weights:
            result = evaluate(
                split_name,
                y_true,
                ai_probabilities,
                expert_probabilities,
                coverage,
                expert_weight,
            )
            results[(split_name, expert_weight)] = result

    best_weight = min(
        args.expert_weights,
        key=lambda weight: (
            results[("validation", weight)].brier_multiclass,
            results[("validation", weight)].log_loss,
            -results[("validation", weight)].f1_macro,
        ),
    )

    print(
        f"split train={len(train)} validation={len(validation)} test={len(test)} "
        f"random_state={args.random_state}"
    )
    sample = results[("validation", args.expert_weights[0])]
    print(
        f"expert coverage validation={sample.expert_coverage:.2%}; "
        f"agreement validation={sample.agreement_rate:.2%}"
    )
    sample = results[("test", args.expert_weights[0])]
    print(
        f"expert coverage test={sample.expert_coverage:.2%}; "
        f"agreement test={sample.agreement_rate:.2%}"
    )
    print()
    print("| AI/Expert | Val F1 | Val Log loss | Val Brier | Test Acc | Test F1 | Test Log loss | Test Brier | Test Top-3 |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for expert_weight in args.expert_weights:
        validation_result = results[("validation", expert_weight)]
        test_result = results[("test", expert_weight)]
        print(
            f"| {(1-expert_weight)*100:.0f}/{expert_weight*100:.0f} "
            f"| {validation_result.f1_macro:.4f} "
            f"| {validation_result.log_loss:.4f} "
            f"| {validation_result.brier_multiclass:.4f} "
            f"| {test_result.accuracy:.4f} "
            f"| {test_result.f1_macro:.4f} "
            f"| {test_result.log_loss:.4f} "
            f"| {test_result.brier_multiclass:.4f} "
            f"| {test_result.top3_accuracy:.4f} |"
        )

    validation_best = results[("validation", best_weight)]
    test_best = results[("test", best_weight)]
    print()
    print(
        f"Selected on validation Brier: AI/Expert={(1-best_weight)*100:.0f}/{best_weight*100:.0f} "
        f"(brier={validation_best.brier_multiclass:.4f}, log_loss={validation_best.log_loss:.4f})"
    )
    print(
        f"Held-out test: accuracy={test_best.accuracy:.4f}, "
        f"f1_macro={test_best.f1_macro:.4f}, log_loss={test_best.log_loss:.4f}, "
        f"brier={test_best.brier_multiclass:.4f}"
    )


if __name__ == "__main__":
    main()
