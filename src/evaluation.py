"""Độ đo dùng chung cho các thí nghiệm phân loại đa lớp."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)


def align_probabilities(
    probabilities: np.ndarray,
    source_classes: list[str] | np.ndarray,
    target_classes: list[str],
) -> np.ndarray:
    """Sắp xếp cột xác suất theo thứ tự nhãn chuẩn của dự án."""
    source_index = {label: index for index, label in enumerate(source_classes)}
    return np.column_stack(
        [probabilities[:, source_index[label]] for label in target_classes]
    )


def multiclass_brier(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str]
) -> float:
    label_to_index = {label: index for index, label in enumerate(classes)}
    one_hot = np.zeros_like(probabilities)
    for row_index, label in enumerate(y_true):
        one_hot[row_index, label_to_index[label]] = 1.0
    return float(np.mean(np.sum((probabilities - one_hot) ** 2, axis=1)))


def multiclass_log_loss(
    y_true: np.ndarray, probabilities: np.ndarray, classes: list[str]
) -> float:
    """Log loss với thứ tự cột xác suất được cố định bởi ``classes``."""
    label_to_index = {label: index for index, label in enumerate(classes)}
    true_columns = np.asarray([label_to_index[label] for label in y_true])
    true_scores = probabilities[np.arange(len(y_true)), true_columns]
    epsilon = np.finfo(float).eps
    return float(-np.mean(np.log(np.clip(true_scores, epsilon, 1 - epsilon))))


def top_k_accuracy(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
    k: int = 3,
) -> float:
    label_to_index = {label: index for index, label in enumerate(classes)}
    top_indices = np.argsort(probabilities, axis=1)[:, -k:]
    hits = [
        label_to_index[label] in indices
        for label, indices in zip(y_true, top_indices)
    ]
    return float(np.mean(hits))


def classification_metrics(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    classes: list[str],
) -> dict[str, float]:
    predictions = np.asarray([classes[index] for index in probabilities.argmax(axis=1)])
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "precision_macro": float(
            precision_score(y_true, predictions, labels=classes, average="macro")
        ),
        "recall_macro": float(
            recall_score(y_true, predictions, labels=classes, average="macro")
        ),
        "f1_macro": float(
            f1_score(y_true, predictions, labels=classes, average="macro")
        ),
        "f1_weighted": float(
            f1_score(y_true, predictions, labels=classes, average="weighted")
        ),
        "log_loss": multiclass_log_loss(y_true, probabilities, classes),
        "brier": multiclass_brier(y_true, probabilities, classes),
        "top3_accuracy": top_k_accuracy(y_true, probabilities, classes, k=3),
    }
