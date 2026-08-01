import numpy as np

from src.evaluation import (
    align_probabilities,
    classification_metrics,
    multiclass_brier,
)


def test_align_probabilities_reorders_columns():
    raw = np.array([[0.2, 0.8]])
    aligned = align_probabilities(raw, ["B", "A"], ["A", "B"])

    np.testing.assert_allclose(aligned, [[0.8, 0.2]])


def test_perfect_probabilities_have_perfect_metrics():
    classes = ["A", "B"]
    y_true = np.array(["A", "B"])
    probabilities = np.array([[1.0, 0.0], [0.0, 1.0]])

    metrics = classification_metrics(y_true, probabilities, classes)

    assert metrics["accuracy"] == 1.0
    assert metrics["f1_macro"] == 1.0
    assert metrics["top3_accuracy"] == 1.0
    assert multiclass_brier(y_true, probabilities, classes) == 0.0
