"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.restaurant import Restaurant
from src.services.restaurant_store import reset_restaurants_cache


@pytest.fixture
def client(monkeypatch):
    sample = [
        Restaurant(
            id="0",
            name="Test Kitchen",
            location="bangalore",
            locality="indiranagar",
            cuisine="italian, cafe",
            rating=4.2,
            cost_for_two=600,
            budget_tier="medium",
        )
    ]
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: sample,
    )
    monkeypatch.setattr("src.data.loader.load_restaurants", lambda **_: sample)
    return TestClient(app)


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_config_summary_excludes_api_key(client):
    response = client.get("/config")
    assert response.status_code == 200
    body = response.json()
    assert "llm_provider" in body
    assert "llm_model" in body
    assert "llm_configured" in body
    assert "cache_path" in body
    assert "api_key" not in body


def test_restaurant_stats(client):
    response = client.get("/restaurants/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["total_restaurants"] == 1
    assert body["sample_restaurant"]["name"] == "Test Kitchen"
