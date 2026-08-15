"""In-memory restaurant store."""

from src.data.loader import load_restaurants
from src.models.restaurant import Restaurant

_restaurants: list[Restaurant] | None = None


def get_restaurants() -> list[Restaurant]:
    global _restaurants
    if _restaurants is None:
        _restaurants = load_restaurants()
    return _restaurants


def reset_restaurants_cache() -> None:
    """Clear the in-memory cache (useful in tests)."""
    global _restaurants
    _restaurants = None
