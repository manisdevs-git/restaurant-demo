"""P0 edge case tests referenced in edge-case.md."""

from unittest.mock import patch

import pandas as pd
import pytest

from src.data.loader import load_restaurants
from src.llm.client import LLMError
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant
from src.services.recommendation_service import get_recommendations


def test_llm07_empty_candidates_skips_llm():
    preferences = UserPreferences(location="Nowhere", budget="medium")
    restaurants = [
        Restaurant(
            id="1",
            name="Test",
            location="bangalore",
            cuisine="italian",
            rating=4.0,
            cost_for_two=500,
            budget_tier="medium",
        )
    ]

    with patch("src.services.recommendation_service.generate_recommendation_json") as mock_llm:
        result = get_recommendations(preferences, restaurants)

    mock_llm.assert_not_called()
    assert result.recommendations == []


def test_llm05_hallucinated_restaurant_discarded():
    preferences = UserPreferences(location="Bangalore", budget="medium")
    restaurants = [
        Restaurant(
            id="1",
            name="Real Place",
            location="bangalore",
            cuisine="italian",
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
        )
    ]
    bad_response = {
        "summary": "Test",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Fake Place",
                "cuisine": "italian",
                "rating": 5.0,
                "estimated_cost": "₹100 for two",
                "explanation": "Not real",
            }
        ],
    }

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=[bad_response, bad_response, LLMError("repair failed")],
    ):
        result = get_recommendations(preferences, restaurants)

    assert result.metadata.llm_used is False
    assert len(result.recommendations) == 1
    assert result.recommendations[0].restaurant_name == "Real Place"


def test_llm06_duplicate_recommendations_deduplicated():
    preferences = UserPreferences(location="Bangalore", budget="medium")
    restaurants = [
        Restaurant(
            id="1",
            name="Real Place",
            location="bangalore",
            cuisine="italian",
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
        )
    ]
    duplicate_response = {
        "summary": "Duplicates",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Real Place",
                "cuisine": "italian",
                "rating": 4.5,
                "estimated_cost": "₹800 for two",
                "explanation": "First",
            },
            {
                "rank": 2,
                "restaurant_name": "Real Place",
                "cuisine": "italian",
                "rating": 4.5,
                "estimated_cost": "₹800 for two",
                "explanation": "Duplicate",
            },
        ],
    }

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        return_value=duplicate_response,
    ):
        result = get_recommendations(preferences, restaurants)

    assert len(result.recommendations) == 1


def test_di01_loader_uses_cache_after_download_failure(tmp_path, monkeypatch):
    from dataclasses import replace

    from src.config import settings
    from src.data.preprocessor import restaurants_to_dataframe

    cache_path = tmp_path / "restaurants.parquet"
    restaurants = [
        Restaurant(
            id="1",
            name="Cached Place",
            location="bangalore",
            cuisine="italian",
            rating=4.0,
            cost_for_two=500,
            budget_tier="medium",
        )
    ]
    from src.data.preprocessor import restaurants_to_dataframe

    restaurants_to_dataframe(restaurants).to_parquet(cache_path, index=False)

    monkeypatch.setattr(
        "src.data.loader.settings",
        replace(settings, cache_path=cache_path),
    )
    monkeypatch.setattr(
        "src.data.loader._download_raw_dataframe",
        lambda: (_ for _ in ()).throw(RuntimeError("network down")),
    )

    loaded = load_restaurants(force_refresh=True)
    assert loaded[0].name == "Cached Place"


def test_di02_loader_rebuilds_on_corrupt_cache(tmp_path, monkeypatch):
    from dataclasses import replace

    from src.config import settings

    cache_path = tmp_path / "restaurants.parquet"
    cache_path.write_text("corrupt", encoding="utf-8")

    raw_dataframe = pd.DataFrame(
        [
            {
                "name": "Fresh Place",
                "address": "Indiranagar, Bangalore",
                "location": "Indiranagar",
                "cuisines": "Italian",
                "rate": "4.0/5",
                "approx_cost(for two people)": "500",
            }
        ]
    )

    monkeypatch.setattr(
        "src.data.loader.settings",
        replace(settings, cache_path=cache_path),
    )
    monkeypatch.setattr("src.data.loader._download_raw_dataframe", lambda: raw_dataframe)

    loaded = load_restaurants()
    assert loaded[0].name == "Fresh Place"
