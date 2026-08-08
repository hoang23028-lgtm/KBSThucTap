from src.cache import PredictionCache, RulesCache


def test_prediction_cache_uses_stable_score_order_and_lru_eviction():
    cache = PredictionCache(max_size=2)
    cache.set({"a": 1, "b": 2}, {"value": "first"})
    cache.set({"c": 3}, {"value": "second"})

    assert cache.get({"b": 2, "a": 1}) == {"value": "first"}

    cache.set({"d": 4}, {"value": "third"})
    assert cache.get({"c": 3}) is None
    assert cache.get({"a": 1, "b": 2}) == {"value": "first"}


def test_rules_cache_does_not_expose_its_internal_list():
    cache = RulesCache()
    cache.load([{"id": 1}])
    returned = cache.get_all()
    returned.append({"id": 2})

    assert cache.is_valid()
    assert cache.get_all() == [{"id": 1}]

    cache.invalidate()
    assert not cache.is_valid()
    assert cache.get_all() == []
