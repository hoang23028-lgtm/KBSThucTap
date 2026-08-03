"""Các độ đo dùng chung cho bài toán gợi ý chuyên ngành đa lớp."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_recall_fscore_support,
    precision_score,
    recall_score,
)


def _validated_probabilities(probabilities: np.ndarray, n_classes: int) -> np.ndarray:
    values = np.asarray(probabilities, dtype=float)
    if values.ndim != 2 or values.shape[1] != n_classes:
        raise ValueError("Ma trận xác suất không khớp số lớp")
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("Xác suất phải là số hữu hạn và không âm")
    totals = values.sum(axis=1, keepdims=True)
    if np.any(totals <= 0):
        raise ValueError("Mỗi hồ sơ phải có ít nhất một điểm xác suất dương")
    return values / totals


def _true_columns(y_true: np.ndarray, classes: list[str]) -> np.ndarray:
    index = {label: position for position, label in enumerate(classes)}
    try:
        return np.asarray([index[label] for label in y_true], dtype=int)
    except KeyError as exc:
        raise ValueError(f"Nhãn không thuộc danh sách lớp: {exc.args[0]}") from exc


def align_probabilities(
    probabilities: np.ndarray,
    source_classes: list[str] | np.ndarray,
    target_classes: list[str],
) -> np.ndarray:
    """Sắp xếp cột xác suất theo thứ tự nhãn chuẩn của dự án."""
    source_index = {label: index for index, label in enumerate(source_classes)}
    missing = [label for label in target_classes if label not in source_index]
    if missing:
        raise ValueError(f"Mô hình thiếu lớp: {', '.join(missing)}")
    return np.column_stack(
        [probabilities[:, source_index[label]] for label in target_classes]
    )


def multiclass_brier(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str]
) -> float:
    values = _validated_probabilities(probabilities, len(classes))
    one_hot = np.zeros_like(values)
    one_hot[np.arange(len(y_true)), _true_columns(y_true, classes)] = 1.0
    return float(np.mean(np.sum((values - one_hot) ** 2, axis=1)))


def multiclass_log_loss(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str]
) -> float:
    """Log loss với thứ tự cột xác suất cố định bởi ``classes``."""
    values = _validated_probabilities(probabilities, len(classes))
    true_scores = values[np.arange(len(y_true)), _true_columns(y_true, classes)]
    return float(-np.mean(np.log(np.clip(true_scores, np.finfo(float).eps, 1.0))))


def rank_of_true_class(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str]
) -> np.ndarray:
    """Trả về thứ hạng 1..C của nhãn đúng; xử lý hòa bằng thứ tự lớp cố định."""
    values = _validated_probabilities(probabilities, len(classes))
    order = np.argsort(-values, axis=1, kind="stable")
    true_columns = _true_columns(y_true, classes)
    return np.argmax(order == true_columns[:, None], axis=1) + 1


def top_k_accuracy(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
    k: int = 3,
) -> float:
    k = min(max(int(k), 1), len(classes))
    return float(np.mean(rank_of_true_class(y_true, probabilities, classes) <= k))


def mean_reciprocal_rank_at_k(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
    k: int = 3,
) -> float:
    ranks = rank_of_true_class(y_true, probabilities, classes)
    reciprocal = np.where(ranks <= k, 1.0 / ranks, 0.0)
    return float(np.mean(reciprocal))


def ndcg_at_k(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
    k: int = 3,
) -> float:
    """NDCG@k cho một nhãn đúng: 1/log2(rank+1), ngoài Top-k bằng 0."""
    ranks = rank_of_true_class(y_true, probabilities, classes)
    gains = np.where(ranks <= k, 1.0 / np.log2(ranks + 1.0), 0.0)
    return float(np.mean(gains))


def expected_calibration_error(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
    n_bins: int = 10,
) -> float:
    """ECE theo độ tin cậy của lớp Top-1, chia khoảng đều trong [0, 1]."""
    values = _validated_probabilities(probabilities, len(classes))
    predictions = values.argmax(axis=1)
    confidence = values.max(axis=1)
    correct = predictions == _true_columns(y_true, classes)
    boundaries = np.linspace(0.0, 1.0, n_bins + 1)
    result = 0.0
    for index in range(n_bins):
        lower, upper = boundaries[index], boundaries[index + 1]
        mask = (confidence >= lower) & (
            confidence <= upper if index == n_bins - 1 else confidence < upper
        )
        if mask.any():
            result += float(mask.mean()) * abs(
                float(correct[mask].mean()) - float(confidence[mask].mean())
            )
    return float(result)


def per_class_metrics(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str], k: int = 3
) -> list[dict[str, float | int | str]]:
    values = _validated_probabilities(probabilities, len(classes))
    predictions = np.asarray([classes[index] for index in values.argmax(axis=1)])
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, predictions, labels=classes, zero_division=0
    )
    ranks = rank_of_true_class(y_true, values, classes)
    rows = []
    for index, label in enumerate(classes):
        label_mask = np.asarray(y_true) == label
        rows.append(
            {
                "major": label,
                "support": int(support[index]),
                "precision": float(precision[index]),
                "recall": float(recall[index]),
                "f1": float(f1[index]),
                "top3_recall": float(np.mean(ranks[label_mask] <= k))
                if label_mask.any()
                else 0.0,
            }
        )
    return rows


def classification_metrics(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
) -> dict[str, float]:
    values = _validated_probabilities(probabilities, len(classes))
    predictions = np.asarray([classes[index] for index in values.argmax(axis=1)])
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, predictions)),
        "precision_macro": float(
            precision_score(
                y_true, predictions, labels=classes, average="macro", zero_division=0
            )
        ),
        "recall_macro": float(
            recall_score(
                y_true, predictions, labels=classes, average="macro", zero_division=0
            )
        ),
        "f1_macro": float(
            f1_score(y_true, predictions, labels=classes, average="macro", zero_division=0)
        ),
        "f1_weighted": float(
            f1_score(
                y_true, predictions, labels=classes, average="weighted", zero_division=0
            )
        ),
        "log_loss": multiclass_log_loss(y_true, values, classes),
        "brier": multiclass_brier(y_true, values, classes),
        "ece": expected_calibration_error(y_true, values, classes),
        "top3_accuracy": top_k_accuracy(y_true, values, classes, k=3),
        "ndcg_at3": ndcg_at_k(y_true, values, classes, k=3),
        "mrr_at3": mean_reciprocal_rank_at_k(y_true, values, classes, k=3),
    }


def paired_stratified_bootstrap(
    y_true: np.ndarray,
    candidate_probabilities: np.ndarray,
    baseline_probabilities: np.ndarray,
    classes: list[str],
    *,
    metric: Callable[[np.ndarray, np.ndarray, list[str]], float] = ndcg_at_k,
    n_resamples: int = 5000,
    random_state: int = 42,
) -> dict[str, float | int]:
    """Bootstrap ghép cặp và phân tầng; delta dương nghĩa là candidate tốt hơn."""
    y_values = np.asarray(y_true)
    candidate = _validated_probabilities(candidate_probabilities, len(classes))
    baseline = _validated_probabilities(baseline_probabilities, len(classes))
    if len(y_values) != len(candidate) or candidate.shape != baseline.shape:
        raise ValueError("Kích thước đầu vào bootstrap không khớp")
    rng = np.random.default_rng(random_state)
    strata = [np.flatnonzero(y_values == label) for label in classes]
    deltas = np.empty(n_resamples, dtype=float)
    for iteration in range(n_resamples):
        sampled = np.concatenate(
            [rng.choice(indices, size=len(indices), replace=True) for indices in strata]
        )
        sampled_y = y_values[sampled]
        deltas[iteration] = metric(sampled_y, candidate[sampled], classes) - metric(
            sampled_y, baseline[sampled], classes
        )
    lower, upper = np.quantile(deltas, [0.025, 0.975])
    return {
        "n_resamples": int(n_resamples),
        "random_state": int(random_state),
        "delta_mean": float(deltas.mean()),
        "ci95_lower": float(lower),
        "ci95_upper": float(upper),
        "probability_candidate_better": float(np.mean(deltas > 0)),
    }
