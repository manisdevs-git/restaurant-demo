"""DEP-02: store load failure keeps /health up and data routes return 503."""

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.services.restaurant_store import reset_restaurants_cache


@pytest.fixture
def client(monkeypatch):
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: (_ for _ in ()).throw(RuntimeError("huggingface unavailable")),
    )
    return TestClient(app, raise_server_exceptions=False)


def test_health_stays_up_when_store_fails(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_metadata_returns_503_when_store_fails(client):
    response = client.get("/metadata/locations")
    assert response.status_code == 503
    assert "huggingface unavailable" in response.json()["detail"]


def test_recommendations_return_503_when_store_fails(client):
    response = client.post(
        "/recommendations",
        json={"location": "Bangalore", "budget": "medium"},
    )
    assert response.status_code == 503


def test_stats_return_503_when_store_empty(monkeypatch):
    reset_restaurants_cache()
    monkeypatch.setattr(
        "src.services.restaurant_store.load_restaurants",
        lambda **_: [],
    )
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/restaurants/stats")
    assert response.status_code == 503
    assert "empty" in response.json()["detail"].lower()
