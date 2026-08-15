"""Integration tests for LLM recommendation flow."""

from unittest.mock import patch

import pytest

from src.llm.client import LLMError
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant
from src.services.recommendation_service import get_recommendations


@pytest.fixture
def sample_restaurants() -> list[Restaurant]:
    return [
        Restaurant(
            id="1",
            name="Italian Place",
            location="bangalore",
            locality="indiranagar",
            cuisine="italian, cafe",
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
            votes=100,
        ),
        Restaurant(
            id="2",
            name="Cafe Milano",
            location="bangalore",
            locality="koramangala",
            cuisine="italian",
            rating=4.3,
            cost_for_two=700,
            budget_tier="medium",
            votes=80,
        ),
        Restaurant(
            id="3",
            name="Budget Chinese",
            location="bangalore",
            locality="btm",
            cuisine="chinese",
            rating=3.8,
            cost_for_two=300,
            budget_tier="low",
            votes=50,
        ),
    ]


@pytest.fixture
def preferences() -> UserPreferences:
    return UserPreferences(
        location="Bangalore",
        budget="medium",
        cuisine="Italian",
        min_rating=4.0,
        additional_preferences="family-friendly",
    )


VALID_LLM_RESPONSE = {
    "summary": "Great Italian options in Bangalore for families.",
    "recommendations": [
        {
            "rank": 1,
            "restaurant_name": "Italian Place",
            "cuisine": "italian, cafe",
            "rating": 4.5,
            "estimated_cost": "₹800 for two",
            "explanation": "Highly rated Italian spot suitable for families.",
        },
        {
            "rank": 2,
            "restaurant_name": "Cafe Milano",
            "cuisine": "italian",
            "rating": 4.3,
            "estimated_cost": "₹700 for two",
            "explanation": "Relaxed Italian cafe with medium pricing.",
        },
    ],
}


def test_llm_valid_json_response(preferences, sample_restaurants):
    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        return_value=VALID_LLM_RESPONSE,
    ):
        result = get_recommendations(preferences, sample_restaurants)

    assert result.metadata.llm_used is True
    assert len(result.recommendations) == 2
    assert all(recommendation.explanation for recommendation in result.recommendations)
    assert result.recommendations[0].restaurant_name == "Italian Place"


def test_llm_fallback_on_failure(preferences, sample_restaurants):
    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("LLM timeout"),
    ):
        result = get_recommendations(preferences, sample_restaurants)

    assert result.metadata.llm_used is False
    assert result.metadata.fallback_reason
    assert len(result.recommendations) > 0
    assert result.recommendations[0].restaurant_name == "Italian Place"


def test_hallucinated_restaurant_filtered(preferences, sample_restaurants):
    hallucinated_response = {
        "summary": "Top picks",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Fake Restaurant",
                "cuisine": "italian",
                "rating": 5.0,
                "estimated_cost": "₹500 for two",
                "explanation": "Not real",
            },
            {
                "rank": 2,
                "restaurant_name": "Italian Place",
                "cuisine": "italian, cafe",
                "rating": 4.5,
                "estimated_cost": "₹800 for two",
                "explanation": "Real place",
            },
        ],
    }

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        return_value=hallucinated_response,
    ):
        result = get_recommendations(preferences, sample_restaurants)

    candidate_names = {restaurant.name for restaurant in sample_restaurants}
    assert all(item.restaurant_name in candidate_names for item in result.recommendations)
    assert all(item.restaurant_name != "Fake Restaurant" for item in result.recommendations)


def test_empty_candidates_skips_llm(sample_restaurants):
    preferences = UserPreferences(location="Bangalore", budget="high", min_rating=5.0)

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
    ) as mock_llm:
        result = get_recommendations(preferences, sample_restaurants)

    mock_llm.assert_not_called()
    assert result.recommendations == []
    assert result.metadata.candidate_count == 0


def test_llm_pads_when_fewer_than_top_k(preferences, sample_restaurants):
    from dataclasses import replace

    from src.config import settings

    partial_response = {
        "summary": "One strong option",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Italian Place",
                "cuisine": "italian, cafe",
                "rating": 4.5,
                "estimated_cost": "₹800 for two",
                "explanation": "Best match",
            }
        ],
    }

    patched_settings = replace(settings, top_k=2)

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        return_value=partial_response,
    ), patch("src.services.recommendation_service.settings", patched_settings):
        result = get_recommendations(preferences, sample_restaurants)

    assert len(result.recommendations) == 2
    assert result.recommendations[1].restaurant_name == "Cafe Milano"
