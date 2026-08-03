import numpy as np

from src.evaluation import (
    align_probabilities,
    classification_metrics,
    mean_reciprocal_rank_at_k,
    multiclass_brier,
    ndcg_at_k,
    paired_stratified_bootstrap,
    per_class_metrics,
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
    assert metrics["balanced_accuracy"] == 1.0
    assert metrics["f1_macro"] == 1.0
    assert metrics["top3_accuracy"] == 1.0
    assert metrics["ndcg_at3"] == 1.0
    assert metrics["mrr_at3"] == 1.0
    assert multiclass_brier(y_true, probabilities, classes) == 0.0


def test_ranking_metrics_reward_higher_rank():
    classes = ["A", "B", "C", "D"]
    y_true = np.array(["A", "A", "A", "A"])
    probabilities = np.array(
        [
            [0.7, 0.2, 0.1, 0.0],
            [0.3, 0.5, 0.1, 0.1],
            [0.2, 0.4, 0.3, 0.1],
            [0.1, 0.4, 0.3, 0.2],
        ]
    )
    assert mean_reciprocal_rank_at_k(y_true, probabilities, classes, 3) == (
        1 + 1 / 2 + 1 / 3
    ) / 4
    assert ndcg_at_k(y_true, probabilities, classes, 3) == np.mean(
        [1, 1 / np.log2(3), 1 / np.log2(4), 0]
    )


def test_per_class_top3_recall_and_bootstrap_are_deterministic():
    classes = ["A", "B", "C", "D"]
    y_true = np.array(["A", "A", "B", "B", "C", "C", "D", "D"])
    perfect = np.eye(4)[[0, 0, 1, 1, 2, 2, 3, 3]]
    uniform = np.full((8, 4), 0.25)
    rows = per_class_metrics(y_true, perfect, classes)
    assert all(row["top3_recall"] == 1.0 for row in rows)
    first = paired_stratified_bootstrap(
        y_true, perfect, uniform, classes, n_resamples=100, random_state=7
    )
    second = paired_stratified_bootstrap(
        y_true, perfect, uniform, classes, n_resamples=100, random_state=7
    )
    assert first == second
    assert first["ci95_lower"] > 0
