"""Integration tests for restaurant loader and cache."""

from dataclasses import replace
from pathlib import Path

import pandas as pd

from src.config import settings
from src.data.loader import load_restaurants
from src.data.preprocessor import restaurants_to_dataframe
from src.models.restaurant import Restaurant


def test_load_restaurants_from_cache(tmp_path, monkeypatch):
    cache_path = tmp_path / "restaurants.parquet"
    restaurants = [
        Restaurant(
            id="0",
            name="Test Kitchen",
            location="bangalore",
            locality="indiranagar",
            cuisine="italian",
            rating=4.2,
            cost_for_two=600,
            budget_tier="medium",
        )
    ]
    restaurants_to_dataframe(restaurants).to_parquet(cache_path, index=False)

    monkeypatch.setattr(
        "src.data.loader.settings",
        replace(settings, cache_path=cache_path),
    )

    loaded = load_restaurants()

    assert len(loaded) == 1
    assert loaded[0].name == "Test Kitchen"
    assert loaded[0].location == "bangalore"


def test_load_restaurants_rebuilds_on_corrupt_cache(tmp_path, monkeypatch):
    cache_path = tmp_path / "restaurants.parquet"
    cache_path.write_text("not-a-parquet-file", encoding="utf-8")

    raw_dataframe = pd.DataFrame(
        [
            {
                "name": "Fallback Kitchen",
                "address": "Koramangala, Bangalore",
                "location": "Koramangala",
                "cuisines": "Chinese",
                "rate": "4.3/5",
                "approx_cost(for two people)": "700",
            }
        ]
    )

    monkeypatch.setattr(
        "src.data.loader.settings",
        replace(settings, cache_path=cache_path),
    )
    monkeypatch.setattr("src.data.loader._download_raw_dataframe", lambda: raw_dataframe)

    loaded = load_restaurants()

    assert len(loaded) == 1
    assert loaded[0].name == "Fallback Kitchen"
    assert cache_path.exists()
    assert pd.read_parquet(cache_path)["name"].iloc[0] == "Fallback Kitchen"
