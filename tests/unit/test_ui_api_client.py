"""Unit tests for Streamlit UI API client helpers."""

from unittest.mock import MagicMock, patch

import httpx
import pytest

from ui.api_client import (
    APIClientError,
    check_health,
    fetch_recommendations,
    prioritize_locations,
)


def test_prioritize_locations_puts_bangalore_first():
    locations = ["whitefield", "bangalore", "delivery only", "india"]
    ordered = prioritize_locations(locations)

    assert ordered[0] == "bangalore"
    assert "delivery only" not in ordered
    assert "india" not in ordered


def test_check_health_returns_true_on_ok():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"status": "ok"}

    with patch("ui.api_client.httpx.get", return_value=mock_response):
        assert check_health() is True


def test_check_health_returns_false_on_connection_error():
    with patch("ui.api_client.httpx.get", side_effect=httpx.ConnectError("failed")):
        assert check_health() is False


def test_fetch_recommendations_posts_expected_payload():
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"summary": "Done", "recommendations": [], "metadata": {}}

    with patch("ui.api_client.httpx.post", return_value=mock_response) as mock_post:
        result = fetch_recommendations(
            location="bangalore",
            budget="medium",
            cuisine="Italian",
            min_rating=4.0,
            additional_preferences="family-friendly",
        )

    assert result["summary"] == "Done"
    mock_post.assert_called_once()
    payload = mock_post.call_args.kwargs["json"]
    assert payload["location"] == "bangalore"
    assert payload["budget"] == "medium"
    assert payload["cuisine"] == "Italian"
    assert payload["min_rating"] == 4.0


def test_fetch_recommendations_raises_api_client_error():
    mock_response = MagicMock()
    mock_response.status_code = 422
    mock_response.text = "validation error"
    mock_response.json.return_value = {"detail": "invalid input"}

    with patch("ui.api_client.httpx.post", return_value=mock_response):
        with pytest.raises(APIClientError, match="422"):
            fetch_recommendations(location="bangalore", budget="medium")
