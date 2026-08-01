"""Đánh giá và hiệu chỉnh trọng số luật trên validation split."""

from __future__ import annotations

from typing import Iterable

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import (
    RULE_MAX_PRECISION_GAP,
    RULE_MIN_LIFT,
    RULE_MIN_PRECISION,
    RULE_MIN_SUPPORT,
)
from src.expert_system import OPERATORS


def stratified_rule_splits(
    wide: pd.DataFrame, random_state: int = 42
) -> dict[str, list[int]]:
    """Tạo split 60/20/20 cố định theo nhãn chuyên ngành."""
    indices = list(range(len(wide)))
    development, test = train_test_split(
        indices,
        test_size=0.2,
        random_state=random_state,
        stratify=wide["major"],
    )
    train, validation = train_test_split(
        development,
        test_size=0.25,
        random_state=random_state,
        stratify=wide.iloc[development]["major"],
    )
    return {"train": train, "validation": validation, "test": test}


def rule_mask(rule: dict, frame: pd.DataFrame) -> pd.Series:
    masks = []
    for condition in rule.get("conditions", []):
        operator = condition["operator"]
        masks.append(
            frame[condition["course"]].map(
                lambda score, op=operator, value=condition["value"]: OPERATORS[op](
                    score, value
                )
            )
        )
    if not masks:
        return pd.Series(False, index=frame.index)
    result = masks[0]
    for mask in masks[1:]:
        result = (
            result | mask if rule.get("logic", "AND") == "OR" else result & mask
        )
    return result


def rule_metrics(rule: dict, frame: pd.DataFrame) -> dict[str, float | int]:
    mask = rule_mask(rule, frame)
    support = int(mask.sum())
    hits = int((mask & (frame["major"] == rule["target_major"])).sum())
    precision = hits / support if support else 0.0
    base_rate = float((frame["major"] == rule["target_major"]).mean())
    # Beta prior tương đương hai quan sát theo tỷ lệ lớp, giảm ảo tưởng 4/4 = 100%.
    smoothed_precision = (
        (hits + 2 * base_rate) / (support + 2) if support else base_rate
    )
    lift = smoothed_precision / base_rate if base_rate else 0.0
    return {
        "support": support,
        "hits": hits,
        "precision": precision,
        "smoothed_precision": smoothed_precision,
        "lift": lift,
    }


def calibrated_weight(
    metrics: dict[str, float | int], base_rate: float
) -> tuple[float, float]:
    """Ánh xạ chất lượng validation thành trọng số 0.05–0.20."""
    smoothed = float(metrics["smoothed_precision"])
    support = int(metrics["support"])
    discrimination = max(0.0, (smoothed - base_rate) / max(1 - base_rate, 1e-9))
    support_reliability = support / (support + 10)
    quality = discrimination * support_reliability
    return round(0.05 + 0.15 * quality, 4), round(quality, 4)


def calibrate_rules(
    rules: Iterable[dict],
    validation: pd.DataFrame,
    test: pd.DataFrame | None = None,
    *,
    min_support: int = RULE_MIN_SUPPORT,
    min_precision: float = RULE_MIN_PRECISION,
    min_lift: float = RULE_MIN_LIFT,
    max_precision_gap: float = RULE_MAX_PRECISION_GAP,
) -> list[dict]:
    """Chỉ bật luật ổn định trên cả validation và test."""
    calibrated = []
    for rule in rules:
        metrics = rule_metrics(rule, validation)
        test_metrics = rule_metrics(rule, test) if test is not None else None
        base_rate = float(
            (validation["major"] == rule["target_major"]).mean()
        )
        weight, quality = calibrated_weight(metrics, base_rate)
        precision_gap = (
            abs(float(metrics["precision"]) - float(test_metrics["precision"]))
            if test_metrics is not None
            else 1.0
        )
        enough_evidence = (
            metrics["support"] >= min_support
            and metrics["precision"] >= min_precision
            and metrics["lift"] >= min_lift
            and test_metrics is not None
            and test_metrics["support"] >= min_support
            and test_metrics["precision"] >= min_precision
            and precision_gap <= max_precision_gap
        )
        calibrated.append(
            {
                **rule,
                "weight": weight,
                # Không tự bật luật đã bị chuyên gia tắt; chỉ có quyền tắt luật yếu.
                "active": bool(rule.get("active", True) and enough_evidence),
                "validation_support": metrics["support"],
                "validation_precision": round(float(metrics["precision"]), 4),
                "validation_lift": round(float(metrics["lift"]), 4),
                "test_support": test_metrics["support"] if test_metrics else None,
                "test_precision": (
                    round(float(test_metrics["precision"]), 4)
                    if test_metrics
                    else None
                ),
                "precision_gap": round(precision_gap, 4),
                "quality_passed": bool(enough_evidence),
                "quality_score": quality,
            }
        )
    return calibrated
