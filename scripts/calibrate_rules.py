"""Hiệu chỉnh trọng số luật bằng validation split và báo cáo test cuối."""

import _bootstrap  # noqa: F401

import argparse

from src.cache import prediction_cache, rules_cache
from src.data_loader import load_raw_data, pivot_student_scores
from src.expert_system import ExpertSystem
from src.rule_quality import calibrate_rules, rule_metrics, stratified_rule_splits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply", action="store_true", help="Ghi trọng số và metrics vào database"
    )
    args = parser.parse_args()

    wide = pivot_student_scores(load_raw_data())
    splits = stratified_rule_splits(wide)
    validation = wide.iloc[splits["validation"]]
    test = wide.iloc[splits["test"]]
    expert = ExpertSystem()
    calibrated = calibrate_rules(expert.get_all_rules(), validation, test)

    print(
        f"split train={len(splits['train'])} "
        f"validation={len(validation)} test={len(test)}"
    )
    for rule in calibrated:
        test_metrics = rule_metrics(rule, test)
        print(
            f"#{rule['id']} {rule['name']}: "
            f"active={rule['active']} weight={rule['weight']:.4f} | "
            f"val support={rule['validation_support']} "
            f"precision={rule['validation_precision']:.3f} "
            f"lift={rule['validation_lift']:.2f} | "
            f"test support={test_metrics['support']} "
            f"precision={test_metrics['precision']:.3f} "
            f"gap={rule['precision_gap']:.3f} "
            f"passed={rule['quality_passed']}"
        )

    if args.apply:
        fields = (
            "weight",
            "active",
            "rule_family",
            "validation_support",
            "validation_precision",
            "validation_lift",
            "test_support",
            "test_precision",
            "precision_gap",
            "quality_passed",
            "quality_score",
            "ruleset_version",
        )
        for rule in calibrated:
            expert.db.update(rule["id"], {field: rule.get(field) for field in fields})
        rules_cache.invalidate()
        prediction_cache.clear()
        expert._load_rules_to_cache()
        print(f"Applied quality metadata to {len(calibrated)} rules.")


if __name__ == "__main__":
    main()
