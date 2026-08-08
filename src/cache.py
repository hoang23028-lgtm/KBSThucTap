"""Bộ nhớ đệm an toàn luồng cho dự đoán và luật chuyên gia."""

from __future__ import annotations

from collections import OrderedDict
import json
from threading import RLock
from typing import Any


class PredictionCache:
    """LRU cache giới hạn kích thước, dùng điểm đầu vào làm khóa ổn định."""

    def __init__(self, max_size: int = 1000):
        if max_size < 1:
            raise ValueError("max_size phải lớn hơn 0")
        self._items: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._max_size = max_size
        self._lock = RLock()

    @staticmethod
    def _key(scores: dict) -> str:
        return json.dumps(
            scores,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )

    def get(self, scores: dict) -> dict[str, Any] | None:
        key = self._key(scores)
        with self._lock:
            value = self._items.get(key)
            if value is not None:
                self._items.move_to_end(key)
            return value

    def set(self, scores: dict, prediction: dict[str, Any]) -> None:
        key = self._key(scores)
        with self._lock:
            self._items[key] = prediction
            self._items.move_to_end(key)
            while len(self._items) > self._max_size:
                self._items.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


class RulesCache:
    """Cache danh sách luật, được làm mới sau mọi thao tác quản trị."""

    def __init__(self):
        self._all_rules: list[dict] | None = None
        self._lock = RLock()

    def load(self, rules: list[dict]) -> None:
        with self._lock:
            self._all_rules = list(rules)

    def get_all(self) -> list[dict]:
        with self._lock:
            return list(self._all_rules or [])

    def invalidate(self) -> None:
        with self._lock:
            self._all_rules = None

    def is_valid(self) -> bool:
        with self._lock:
            return self._all_rules is not None


prediction_cache = PredictionCache(max_size=1000)
rules_cache = RulesCache()
