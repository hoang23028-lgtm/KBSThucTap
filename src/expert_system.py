"""Hệ chuyên gia với database backend và caching."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from src.cache import prediction_cache, rules_cache
from src.config import COURSES, MAJORS
from src.database import open_db
from src.default_rules import default_rules
from src.rule_utils import normalize_rule, parse_conditions

OPERATORS = {
    ">=": lambda a, b: a >= b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
}

QUALITY_FIELDS = (
    "weight",
    "active",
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


@lru_cache(maxsize=1)
def _rule_evaluation_frames():
    """Đọc và chia dữ liệu một lần cho kiểm chứng/migration luật."""
    from src.data_loader import load_raw_data, pivot_student_scores
    from src.rule_quality import stratified_rule_splits

    wide = pivot_student_scores(load_raw_data())
    splits = stratified_rule_splits(wide)
    return wide.iloc[splits["validation"]], wide.iloc[splits["test"]]


class ExpertSystem:
    def __init__(self, db_path: Path | None = None):
        self.db = open_db(db_path, rules=True)
        self.db_path = self.db.db_path

        if self.db.count() == 0:
            self.seed_default_rules()
        else:
            self._backfill_quality_metadata()

        self._load_rules_to_cache()

    def _load_rules_to_cache(self) -> None:
        rules_cache.load([normalize_rule(r) for r in self.db.all()])

    def seed_default_rules(self) -> int:
        self.db.replace_rules(self._calibrate(default_rules()))
        prediction_cache.clear()
        rules_cache.invalidate()
        self._load_rules_to_cache()
        return self.db.count()

    def _calibrate(self, rules: list[dict]) -> list[dict]:
        """Tính chỉ số validation/test theo split cố định 60/20/20."""
        from src.default_rules import RULESET_VERSION
        from src.rule_quality import calibrate_rules

        validation, test = _rule_evaluation_frames()
        calibrated = calibrate_rules(rules, validation, test)
        return [{**rule, "ruleset_version": RULESET_VERSION} for rule in calibrated]

    def _backfill_quality_metadata(self) -> None:
        """Bổ sung chỉ số còn thiếu cho database cũ, gồm Supabase production."""
        rules = [normalize_rule(rule) for rule in self.db.all()]
        missing = [
            rule
            for rule in rules
            if any(
                rule.get(field) is None
                for field in QUALITY_FIELDS
                if field not in {"weight", "active"}
            )
        ]
        if not missing:
            return

        valid_rules = [rule for rule in rules if self.validate_rule(rule)[0]]
        calibrated_by_id = {
            int(rule["id"]): rule for rule in self._calibrate(valid_rules)
        }
        for rule in missing:
            calibrated = calibrated_by_id.get(int(rule["id"]))
            if calibrated is None:
                continue
            self.db.update(
                int(rule["id"]),
                {field: calibrated.get(field) for field in QUALITY_FIELDS},
            )

    def get_all_rules(self) -> list[dict]:
        return [normalize_rule(r) for r in rules_cache.get_all()]

    def add_rule(self, rule: dict) -> int:
        pending_rule = {
            **rule,
            "active": False,
            "quality_passed": False,
        }
        rule_id = self.db.insert(pending_rule)
        rules_cache.invalidate()
        prediction_cache.clear()
        self._load_rules_to_cache()
        return rule_id

    def update_rule(self, rule_id: int, updates: dict) -> None:
        if {"conditions", "logic", "action_type", "target_major", "rule_family"} & set(
            updates
        ):
            updates = {
                **updates,
                "validation_support": None,
                "validation_precision": None,
                "validation_lift": None,
                "test_support": None,
                "test_precision": None,
                "precision_gap": None,
                "quality_passed": False,
                "quality_score": None,
                "active": False,
            }
        self.db.update(rule_id, updates)
        rules_cache.invalidate()
        prediction_cache.clear()
        self._load_rules_to_cache()

    def delete_rule(self, rule_id: int) -> None:
        self.db.remove(rule_id)
        rules_cache.invalidate()
        prediction_cache.clear()
        self._load_rules_to_cache()

    def get_rule(self, rule_id: int) -> Optional[dict]:
        row = self.db.get_by_id(rule_id)
        return normalize_rule(row) if row else None

    def toggle_rule(self, rule_id: int, active: bool) -> None:
        rule = self.get_rule(rule_id)
        if active and (rule is None or not rule.get("quality_passed", False)):
            raise ValueError(
                "Luật chưa đạt chuẩn support, precision, lift và độ ổn định validation/test."
            )
        self.db.update(rule_id, {"active": active})
        rules_cache.invalidate()
        prediction_cache.clear()
        self._load_rules_to_cache()

    def search_rules(self, keyword: str) -> list[dict]:
        keyword_lower = keyword.lower()
        return [
            rule
            for rule in self.get_all_rules()
            if keyword_lower in rule.get("name", "").lower()
            or keyword_lower in rule.get("description", "").lower()
            or keyword_lower in rule.get("target_major", "").lower()
        ]

    def validate_rule(self, rule: dict) -> tuple[bool, str]:
        required = ["name", "conditions", "action_type", "target_major", "weight"]
        for field in required:
            if field not in rule or rule[field] in (None, "", []):
                return False, f"Thiếu trường bắt buộc: {field}"

        if not isinstance(rule.get("conditions"), (list, dict)):
            return False, "Điều kiện phải là danh sách hoặc từ điển"

        if rule["action_type"] not in ("boost", "exclude"):
            return False, "Loại hành động phải là 'boost' hoặc 'exclude'"

        if rule["target_major"] not in MAJORS:
            return False, "Chuyên ngành đích không hợp lệ"

        if rule.get("logic", "AND") not in ("AND", "OR"):
            return False, "Logic phải là 'AND' hoặc 'OR'"

        if not isinstance(rule.get("rule_family", ""), str):
            return False, "Nhóm luật (family) phải là chuỗi"

        try:
            if int(rule.get("priority", 0)) < 0:
                return False, "Độ ưu tiên phải là số nguyên không âm"
        except (TypeError, ValueError):
            return False, "Độ ưu tiên phải là số nguyên"

        conditions = (
            rule["conditions"]
            if isinstance(rule["conditions"], list)
            else [rule["conditions"]]
        )
        for index, condition in enumerate(conditions, start=1):
            if not isinstance(condition, dict):
                return False, f"Điều kiện {index} không hợp lệ"
            if condition.get("course") not in COURSES:
                return False, f"Môn học ở điều kiện {index} không hợp lệ"
            if condition.get("operator") not in OPERATORS:
                return False, f"Toán tử ở điều kiện {index} không hợp lệ"
            try:
                threshold = float(condition.get("value"))
                if not 0 <= threshold <= 100:
                    return False, f"Ngưỡng điểm ở điều kiện {index} phải nằm trong khoảng 0-100"
            except (TypeError, ValueError):
                return False, f"Ngưỡng điểm ở điều kiện {index} phải là số"

        try:
            weight = float(rule.get("weight", 0))
            if not 0 <= weight <= 1:
                return False, "Trọng số phải nằm trong khoảng 0-1"
            if rule["action_type"] == "exclude" and weight != 0:
                return False, "Luật loại trừ phải có trọng số bằng 0"
        except (TypeError, ValueError):
            return False, "Trọng số phải là số"

        return True, "OK"

    def infer(self, scores: dict) -> tuple[dict[str, float], list]:
        """Suy diễn: trả về (xác suất theo ngành, danh sách luật kích hoạt)."""
        expert_proba = {major: 0.0 for major in MAJORS}
        matched_rules = []
        excluded_majors = set()

        for rule in rules_cache.get_all():
            if not rule.get("active", True):
                continue

            conditions = rule.get("conditions") or []
            if not isinstance(conditions, list):
                conditions = parse_conditions(conditions)

            if self._check_conditions(rule, scores, conditions):
                matched_rules.append(rule)

        # Các luật lồng nhau trong cùng family mô tả cùng một bằng chứng. Chỉ
        # lấy luật cụ thể nhất để tránh cộng dồn quá mức.
        boost_families = {}
        for rule in matched_rules:
            if rule["action_type"] == "exclude":
                excluded_majors.add(rule["target_major"])
                continue
            family = rule.get("rule_family") or f"rule_{rule.get('id', 0)}"
            key = (rule["target_major"], family)
            boost_families.setdefault(key, []).append(rule)

        selected_boosts = []
        for family_rules in boost_families.values():
            def selection_rank(rule: dict) -> tuple:
                specificity = sum(
                    (
                        float(condition["value"])
                        if condition["operator"] in (">", ">=")
                        else 100 - float(condition["value"])
                    )
                    for condition in (rule.get("conditions") or [])
                )
                return (
                    int(rule.get("priority") or 0),
                    len(rule.get("conditions") or []),
                    specificity,
                    float(rule.get("validation_precision") or 0),
                    float(rule.get("weight") or 0),
                )

            selected = max(family_rules, key=selection_rank)
            effective_weight = max(
                float(rule.get("weight") or 0) for rule in family_rules
            )
            selected_boosts.append((selected, effective_weight))

        selected_rules = selected_boosts + [
            (rule, 0.0)
            for rule in matched_rules
            if rule["action_type"] == "exclude"
        ]
        fired_rules = []
        for rule, effective_weight in selected_rules:
            fired_rules.append(
                {
                    "rule_id": rule.get("id", 0),
                    "name": rule["name"],
                    "description": rule["description"],
                    "action_type": rule["action_type"],
                    "target_major": rule["target_major"],
                    "weight": effective_weight,
                    "calibrated_weight": rule["weight"],
                    "rule_family": rule.get("rule_family", ""),
                    "validation_precision": rule.get("validation_precision"),
                    "validation_support": rule.get("validation_support"),
                }
            )
            if rule["action_type"] == "boost":
                expert_proba[rule["target_major"]] += effective_weight

        # Áp dụng loại trừ sau tất cả luật boost để kết quả không phụ thuộc
        # vào thứ tự bản ghi trong database.
        for major in excluded_majors:
            expert_proba[major] = 0.0

        total = sum(expert_proba.values())
        if total > 0:
            expert_proba = {k: round(v / total, 4) for k, v in expert_proba.items()}

        return expert_proba, fired_rules

    def _check_conditions(
        self, rule: dict, scores: dict, conditions: list | None = None
    ) -> bool:
        if conditions is None:
            conditions = rule.get("conditions", [])

        if not conditions:
            return False

        logic = rule.get("logic", "AND")
        if logic == "AND":
            return all(self._eval_condition(cond, scores) for cond in conditions)
        if logic == "OR":
            return any(self._eval_condition(cond, scores) for cond in conditions)
        return False

    @staticmethod
    def _eval_condition(condition: dict, scores: dict) -> bool:
        course = condition["course"]
        operator = condition["operator"]
        value = condition["value"]
        score = scores.get(course, 0.0)

        if operator not in OPERATORS:
            return False

        return OPERATORS[operator](score, value)
