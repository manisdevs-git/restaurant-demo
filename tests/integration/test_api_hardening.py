"""API hardening tests for Phase 6."""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.models.restaurant import Restaurant
from src.services.restaurant_store import reset_restaurants_cache


@pytest.fixture
def client(monkeypatch):
    sample = [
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
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: sample,
    )
    return TestClient(app, raise_server_exceptions=False)


def test_malformed_json_returns_422(client):
    response = client.post(
        "/recommendations",
        content="not-json",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422


def test_invalid_budget_returns_422(client):
    response = client.post(
        "/recommendations",
        json={"location": "Bangalore", "budget": "invalid"},
    )
    assert response.status_code == 422


def test_internal_error_returns_500_without_trace(client):
    with patch(
        "src.api.routes.get_recommendations",
        side_effect=RuntimeError("boom"),
    ):
        response = client.post(
            "/recommendations",
            json={"location": "Bangalore", "budget": "medium"},
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error"
    assert "boom" not in response.text
    assert "Traceback" not in response.text


def test_openapi_docs_available(client):
    response = client.get("/docs")
    assert response.status_code == 200
