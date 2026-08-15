"""Integration tests for filter and metadata API endpoints."""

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
        ),
        Restaurant(
            id="2",
            name="Budget Chinese",
            location="bangalore",
            locality="btm",
            cuisine="chinese",
            rating=3.8,
            cost_for_two=300,
            budget_tier="low",
        ),
        Restaurant(
            id="3",
            name="Delhi Spot",
            location="delhi",
            locality="connaught place",
            cuisine="north indian",
            rating=4.2,
            cost_for_two=600,
            budget_tier="medium",
        ),
    ]


@pytest.fixture
def client(monkeypatch, sample_restaurants):
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: sample_restaurants,
    )
    monkeypatch.setattr("src.data.loader.load_restaurants", lambda **_: sample_restaurants)
    return TestClient(app)


def test_metadata_locations(client):
    response = client.get("/metadata/locations")

    assert response.status_code == 200
    assert response.json()["locations"] == ["bangalore", "delhi"]


def test_metadata_cuisines(client):
    response = client.get("/metadata/cuisines", params={"location": "bangalore"})

    assert response.status_code == 200
    body = response.json()
    assert body["location"] == "bangalore"
    assert "italian" in body["cuisines"]
    assert "north indian" not in body["cuisines"]


def test_filter_happy_path(client):
    response = client.post(
        "/filter",
        json={
            "location": "Bangalore",
            "budget": "medium",
            "cuisine": "Italian",
            "min_rating": 4.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_count"] == 1
    assert body["candidates"][0]["name"] == "Italian Place"


def test_filter_empty_result_includes_suggestions(client):
    response = client.post(
        "/filter",
        json={
            "location": "Bangalore",
            "budget": "low",
            "min_rating": 5.0,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["candidate_count"] == 0
    assert body["suggestions"]


def test_filter_validation_error(client):
    response = client.post(
        "/filter",
        json={"budget": "medium"},
    )

    assert response.status_code == 422
