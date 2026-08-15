"""Unit tests for fallback recommendations."""

from src.llm.fallback import build_fallback_recommendations
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant


def test_build_fallback_recommendations():
    preferences = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian")
    candidates = [
        Restaurant(
            id="1",
            name="Italian Place",
            location="bangalore",
            locality="indiranagar",
            cuisine="italian",
            rating=4.5,
            cost_for_two=800,
            budget_tier="medium",
        )
    ]

    result = build_fallback_recommendations(
        preferences,
        candidates,
        candidate_count=1,
        fallback_reason="LLM timeout",
    )

    assert result.metadata.llm_used is False
    assert result.metadata.fallback_reason == "LLM timeout"
    assert len(result.recommendations) == 1
    assert "Italian Place" in result.recommendations[0].explanation
