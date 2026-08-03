"""Tiện ích parse và chuẩn hóa luật chuyên gia."""

from __future__ import annotations

import ast
import json
from typing import Any


def parse_conditions(raw: Any) -> list[dict]:
    """Chuyển conditions từ JSON string / list sang list dict."""
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        parsed: Any = raw
        # Dữ liệu cũ từng bị JSON hóa hai lần. Giải mã tối đa hai lớp để
        # tương thích ngược nhưng không chấp nhận chuỗi lồng nhau vô hạn.
        for _ in range(2):
            if not isinstance(parsed, str):
                break
            try:
                parsed = json.loads(parsed)
            except json.JSONDecodeError:
                try:
                    parsed = ast.literal_eval(parsed)
                except (ValueError, SyntaxError):
                    return []
        return parsed if isinstance(parsed, list) else []
    return []


def normalize_rule(rule: dict) -> dict:
    """Chuẩn hóa rule từ database (parse conditions, thêm doc_id)."""
    result = dict(rule)
    result["conditions"] = parse_conditions(result.get("conditions"))
    result["doc_id"] = result.get("id", result.get("doc_id"))
    if "active" in result:
        result["active"] = bool(result["active"])
    if "quality_passed" in result:
        result["quality_passed"] = bool(result["quality_passed"])
    return result
