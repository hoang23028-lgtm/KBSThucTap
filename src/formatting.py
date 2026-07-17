"""Định dạng số nhất quán cho nội dung hiển thị."""

from __future__ import annotations

import math
from typing import Any


def format_number(value: Any, max_decimals: int = 3) -> str:
    """Bỏ số 0 thừa ở cuối nhưng giữ phần thập phân có ý nghĩa."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)

    if not math.isfinite(number):
        return str(value)

    text = f"{number:.{max_decimals}f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def format_percent(value: Any, max_decimals: int = 1) -> str:
    """Định dạng một tỷ lệ 0–1 thành phần trăm không có số 0 thừa."""
    try:
        scaled = float(value) * 100
    except (TypeError, ValueError):
        return str(value)
    return f"{format_number(scaled, max_decimals)}%"
