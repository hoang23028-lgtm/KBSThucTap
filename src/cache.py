"""Bộ nhớ đệm trong tiến trình cho dự đoán và luật chuyên gia."""

from hashlib import md5
from typing import Any, Dict, Optional
import json


class PredictionCache:
    """Cache cho model predictions dựa trên input scores."""
    
    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, Any] = {}
        self.max_size = max_size
        self.hits = 0
        self.misses = 0

    @staticmethod
    def _hash_scores(scores: dict) -> str:
        """Tạo hash từ dictionary scores."""
        sorted_items = sorted(scores.items())
        json_str = json.dumps(sorted_items)
        return md5(json_str.encode()).hexdigest()

    def get(self, scores: dict) -> Optional[dict]:
        """Lấy cached prediction."""
        key = self._hash_scores(scores)
        if key in self.cache:
            self.hits += 1
            return self.cache[key]
        self.misses += 1
        return None

    def set(self, scores: dict, prediction: dict) -> None:
        """Lưu prediction vào cache."""
        if len(self.cache) >= self.max_size:
            # Xóa entry cũ nhất (simple FIFO)
            first_key = next(iter(self.cache))
            del self.cache[first_key]
        
        key = self._hash_scores(scores)
        self.cache[key] = prediction

    def clear(self) -> None:
        """Xóa tất cả cache."""
        self.cache.clear()
        self.hits = 0
        self.misses = 0

    def stats(self) -> dict:
        """Trả về cache statistics."""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "size": len(self.cache),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.1f}%",
            "max_size": self.max_size,
        }


class RulesCache:
    """Cache cho expert system rules (lưu tất cả rules vào memory)."""
    
    def __init__(self):
        self._all_rules: Optional[list] = None
        self._is_dirty = True

    def load(self, rules: list) -> None:
        """Tải tất cả rules vào cache."""
        self._all_rules = rules
        self._is_dirty = False

    def get_all(self) -> list:
        """Lấy tất cả rules từ cache."""
        return self._all_rules or []

    def invalidate(self) -> None:
        """Invalidate cache (sử dụng khi rules thay đổi)."""
        self._all_rules = None
        self._is_dirty = True

    def is_valid(self) -> bool:
        """Check xem cache còn valid không."""
        return not self._is_dirty


# Global cache instances
prediction_cache = PredictionCache(max_size=1000)
rules_cache = RulesCache()
