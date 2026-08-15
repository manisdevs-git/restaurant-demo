"""HTTP client for the FastAPI backend used by the Streamlit UI."""

from __future__ import annotations

import os
from typing import Any

import httpx

DEFAULT_API_BASE_URL = "http://localhost:8000"
API_TIMEOUT_SECONDS = 60.0


class APIClientError(Exception):
    """Raised when the backend API returns an error."""


def get_api_base_url() -> str:
    return os.getenv("API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/")


def _get(path: str, *, params: dict[str, str] | None = None) -> dict[str, Any]:
    url = f"{get_api_base_url()}{path}"
    try:
        response = httpx.get(url, params=params, timeout=API_TIMEOUT_SECONDS)
    except httpx.RequestError as exc:
        raise APIClientError(
            f"Could not reach the API at {get_api_base_url()}. "
            "Start the backend with: uvicorn src.main:app --reload"
        ) from exc

    if response.status_code >= 400:
        raise APIClientError(f"API error {response.status_code}: {response.text}")

    return response.json()


def _post(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    url = f"{get_api_base_url()}{path}"
    try:
        response = httpx.post(url, json=payload, timeout=API_TIMEOUT_SECONDS)
    except httpx.RequestError as exc:
        raise APIClientError(
            f"Could not reach the API at {get_api_base_url()}. "
            "Start the backend with: uvicorn src.main:app --reload"
        ) from exc

    if response.status_code >= 400:
        detail = response.text
        try:
            detail = response.json().get("detail", detail)
        except ValueError:
            pass
        raise APIClientError(f"API error {response.status_code}: {detail}")

    return response.json()


def check_health() -> bool:
    try:
        payload = _get("/health")
    except APIClientError:
        return False
    return payload.get("status") == "ok"


def fetch_locations() -> list[str]:
    payload = _get("/metadata/locations")
    return payload.get("locations", [])


def fetch_cuisines(location: str | None = None) -> list[str]:
    params = {"location": location} if location else None
    payload = _get("/metadata/cuisines", params=params)
    return payload.get("cuisines", [])


def fetch_recommendations(
    *,
    location: str,
    budget: str,
    cuisine: str | None = None,
    min_rating: float | None = None,
    additional_preferences: str | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "location": location,
        "budget": budget,
    }
    if cuisine:
        body["cuisine"] = cuisine
    if min_rating is not None and min_rating > 0:
        body["min_rating"] = min_rating
    if additional_preferences:
        body["additional_preferences"] = additional_preferences

    return _post("/recommendations", body)


def prioritize_locations(locations: list[str]) -> list[str]:
    """Put common cities first and hide noisy low-value entries from the dropdown."""
    blocked = {"delivery only", "india", "karnataka"}
    preferred = ["bangalore"]
    unique = sorted(set(locations))

    ordered: list[str] = [loc for loc in preferred if loc in unique]
    ordered.extend(
        loc
        for loc in unique
        if loc not in ordered and loc not in blocked and len(loc) > 2
    )
    return ordered
