"""Integration tests for recommendations API endpoint."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.restaurant import Restaurant
from src.services.restaurant_store import reset_restaurants_cache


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
        )
    ]


@pytest.fixture
def client(monkeypatch, sample_restaurants):
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: sample_restaurants,
    )
    return TestClient(app)


def test_recommendations_endpoint_uses_fallback_without_llm(client):
    response = client.post(
        "/recommendations",
        json={
            "location": "Bangalore",
            "budget": "medium",
            "cuisine": "Italian",
            "min_rating": 4.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["metadata"]["llm_used"] is False
    assert len(body["recommendations"]) == 1
    assert body["recommendations"][0]["restaurant_name"] == "Italian Place"


def test_recommendations_endpoint_with_mock_llm(client):
    mock_response = {
        "summary": "A great Italian pick.",
        "recommendations": [
            {
                "rank": 1,
                "restaurant_name": "Italian Place",
                "cuisine": "italian, cafe",
                "rating": 4.5,
                "estimated_cost": "₹800 for two",
                "explanation": "Perfect Italian option for your preferences.",
            }
        ],
    }

    with patch(
        "src.services.recommendation_service.generate_recommendation_json",
        return_value=mock_response,
    ):
        response = client.post(
            "/recommendations",
            json={
                "location": "Bangalore",
                "budget": "medium",
                "cuisine": "Italian",
                "min_rating": 4.0,
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert body["metadata"]["llm_used"] is True
    assert body["summary"] == "A great Italian pick."
