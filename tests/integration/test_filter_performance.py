"""Performance test for filter engine on full dataset."""

import time

import pytest

from src.config import settings
from src.data.filter import filter_restaurants
from src.data.loader import load_restaurants
from src.models.preferences import UserPreferences


@pytest.mark.skipif(not settings.cache_path.exists(), reason="Requires processed dataset cache")
def test_filter_performance_under_500ms():
    restaurants = load_restaurants()
    preferences = UserPreferences(location="bangalore", budget="medium", cuisine="italian")

    start = time.perf_counter()
    results = filter_restaurants(preferences, restaurants)
    elapsed = time.perf_counter() - start

    assert len(results) > 0
    assert elapsed < 0.5, f"Filter took {elapsed:.3f}s, expected < 0.5s"
