"""Stability tests for repeated API calls."""

import time
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.llm.client import LLMError
from src.main import app
from src.models.restaurant import Restaurant
from src.services.restaurant_store import reset_restaurants_cache


def test_five_consecutive_recommendation_calls(monkeypatch):
    sample = [
        Restaurant(
            id=str(index),
            name=f"Place {index}",
            location="bangalore",
            cuisine="italian",
            rating=4.0 + index * 0.1,
            cost_for_two=500 + index * 100,
            budget_tier="medium",
        )
        for index in range(5)
    ]
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: sample,
    )
    client = TestClient(app)
    payload = {"location": "Bangalore", "budget": "medium", "cuisine": "Italian"}
    durations: list[float] = []

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        side_effect=LLMError("use fallback"),
    ):
        for _ in range(5):
            start = time.perf_counter()
            response = client.post("/recommendations", json=payload)
            durations.append(time.perf_counter() - start)
            assert response.status_code == 200

    assert max(durations) <= min(durations) * 5 + 0.5
