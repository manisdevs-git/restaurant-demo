"""Restaurant filter engine."""

from __future__ import annotations

import logging

from src.config import settings
from src.data.preprocessor import normalize_location, normalize_text
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant

logger = logging.getLogger(__name__)


def _matches_location(restaurant: Restaurant, query: str) -> bool:
    normalized_query = normalize_location(query)
    if not normalized_query:
        return False

    if normalized_query in restaurant.location:
        return True

    if restaurant.locality and normalized_query in restaurant.locality:
        return True

    return False


def _matches_cuisine(restaurant: Restaurant, query: str | None) -> bool:
    if not query:
        return True

    normalized_query = normalize_text(query)
    if not normalized_query:
        return True

    if normalized_query in restaurant.cuisine:
        return True

    cuisine_parts = [part.strip() for part in restaurant.cuisine.split(",") if part.strip()]
    return any(normalized_query in part or part in normalized_query for part in cuisine_parts)


def _matches_rating(restaurant: Restaurant, min_rating: float | None) -> bool:
    if min_rating is None:
        return True
    if restaurant.rating is None:
        return False
    return restaurant.rating >= min_rating


def _matches_budget(restaurant: Restaurant, budget: str) -> bool:
    if restaurant.budget_tier is None:
        return False
    return restaurant.budget_tier == budget


def _sort_key(restaurant: Restaurant) -> tuple[float, int]:
    rating = restaurant.rating if restaurant.rating is not None else -1.0
    votes = restaurant.votes if restaurant.votes is not None else 0
    return (rating, votes)


def filter_restaurants(
    preferences: UserPreferences,
    restaurants: list[Restaurant],
    *,
    max_candidates: int | None = None,
) -> list[Restaurant]:
    """Return restaurants matching user preferences, ranked by rating then votes."""
    if not restaurants:
        return []

    cap = max_candidates if max_candidates is not None else settings.max_candidates

    filtered = [
        restaurant
        for restaurant in restaurants
        if _matches_location(restaurant, preferences.location)
        and _matches_cuisine(restaurant, preferences.cuisine)
        and _matches_rating(restaurant, preferences.min_rating)
        and _matches_budget(restaurant, preferences.budget)
    ]

    filtered.sort(key=_sort_key, reverse=True)
    capped = filtered[:cap]
    logger.info(
        "Filtered %d candidates from %d restaurants (cap=%d)",
        len(capped),
        len(restaurants),
        cap,
    )
    return capped


def get_available_locations(restaurants: list[Restaurant]) -> list[str]:
    """Return sorted unique city/locality values for UI dropdowns."""
    locations = {restaurant.location for restaurant in restaurants if restaurant.location}
    return sorted(locations)


def get_available_cuisines(
    restaurants: list[Restaurant],
    location: str | None = None,
) -> list[str]:
    """Return sorted unique cuisines, optionally scoped to a location."""
    scoped = restaurants
    if location:
        scoped = [
            restaurant
            for restaurant in restaurants
            if _matches_location(restaurant, location)
        ]

    cuisines: set[str] = set()
    for restaurant in scoped:
        for part in restaurant.cuisine.split(","):
            cleaned = part.strip()
            if cleaned:
                cuisines.add(cleaned)

    return sorted(cuisines)


def describe_active_filters(preferences: UserPreferences) -> list[str]:
    """Human-readable list of filters applied."""
    filters = [
        f"location:{preferences.location}",
        f"budget:{preferences.budget}",
    ]
    if preferences.cuisine:
        filters.append(f"cuisine:{preferences.cuisine}")
    if preferences.min_rating is not None:
        filters.append(f"min_rating:{preferences.min_rating}")
    return filters
