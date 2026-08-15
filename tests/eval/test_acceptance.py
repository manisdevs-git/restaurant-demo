"""End-to-end acceptance tests from eval.md."""

from unittest.mock import patch

import pytest

from src.config import settings
from src.data.loader import load_restaurants
from src.llm.client import LLMError
from src.models.preferences import UserPreferences
from src.services.recommendation_service import get_recommendations


@pytest.fixture(scope="module")
def restaurants():
    if not settings.cache_path.exists():
        pytest.skip("Requires processed dataset cache")
    return load_restaurants()


@pytest.mark.skipif(not settings.cache_path.exists(), reason="Requires processed dataset cache")
def test_acc01_italian_in_bangalore(restaurants):
    preferences = UserPreferences(
        location="Bangalore",
        budget="medium",
        cuisine="Italian",
    )

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("skip llm"),
    ):
        result = get_recommendations(preferences, restaurants)

    assert result.metadata.candidate_count > 0
    assert len(result.recommendations) > 0
    assert all(item.explanation for item in result.recommendations)
    assert all("italian" in item.cuisine.lower() for item in result.recommendations)


@pytest.mark.skipif(not settings.cache_path.exists(), reason="Requires processed dataset cache")
def test_acc02_budget_conscious_user(restaurants):
    preferences = UserPreferences(
        location="Bangalore",
        budget="low",
        min_rating=3.5,
    )

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("skip llm"),
    ):
        result = get_recommendations(preferences, restaurants)

    assert result.metadata.candidate_count > 0
    assert len(result.recommendations) > 0


@pytest.mark.skipif(not settings.cache_path.exists(), reason="Requires processed dataset cache")
def test_acc03_quality_focused_user(restaurants):
    preferences = UserPreferences(location="Bangalore", budget="medium", min_rating=4.5)

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("skip llm"),
    ):
        result = get_recommendations(preferences, restaurants)

    if result.metadata.candidate_count == 0:
        pytest.skip("No candidates met 4.5+ rating in cached dataset slice")

    for item in result.recommendations:
        assert item.rating is None or item.rating >= 4.5


@pytest.mark.skipif(not settings.cache_path.exists(), reason="Requires processed dataset cache")
def test_acc05_unsupported_city(restaurants):
    preferences = UserPreferences(location="InvalidCity", budget="medium")

    result = get_recommendations(preferences, restaurants)

    assert result.recommendations == []
    assert result.metadata.candidate_count == 0
    assert result.metadata.suggestions


def test_acc06_system_without_llm():
    from src.models.restaurant import Restaurant

    restaurants = [
        Restaurant(
            id="1",
            name="Italian Place",
            location="bangalore",
            cuisine="italian",
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
        )
    ]
    preferences = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian")

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("LLM API key is not configured"),
    ):
        result = get_recommendations(preferences, restaurants)

    assert result.metadata.llm_used is False
    assert len(result.recommendations) > 0
