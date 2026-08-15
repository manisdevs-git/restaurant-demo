"""Unit tests for LLM prompts."""

from src.llm.prompts import build_messages
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant


def test_build_messages_includes_all_candidates():
    preferences = UserPreferences(location="Bangalore", budget="medium")
    candidates = [
        Restaurant(
            id=str(index),
            name=f"Restaurant {index}",
            location="bangalore",
            cuisine="italian",
            rating=4.0,
            cost_for_two=500,
            budget_tier="medium",
        )
        for index in range(3)
    ]

    messages = build_messages(preferences, candidates, top_k=5)
    user_content = messages[1]["content"]

    assert "Restaurant 0" in user_content
    assert "Restaurant 1" in user_content
    assert "Restaurant 2" in user_content
    assert '"location": "Bangalore"' in user_content or "Bangalore" in user_content
