"""In-memory restaurant store."""

from __future__ import annotations

import logging
import threading

from src.data.loader import load_restaurants
from src.models.restaurant import Restaurant

logger = logging.getLogger(__name__)

_restaurants: list[Restaurant] | None = None
_load_error: str | None = None
_lock = threading.Lock()


class StoreUnavailableError(Exception):
    """Raised when restaurant data is not loaded. API maps this to HTTP 503."""


def is_store_ready() -> bool:
    return _restaurants is not None and len(_restaurants) > 0


def get_store_error() -> str | None:
    return _load_error


def try_load_restaurants() -> bool:
    """Load the store without raising. Returns True when data is ready."""
    global _restaurants, _load_error
    with _lock:
        if is_store_ready():
            return True
        try:
            loaded = load_restaurants()
        except Exception as exc:
            _restaurants = None
            _load_error = str(exc) or exc.__class__.__name__
            logger.exception("Failed to load restaurants")
            return False

        if not loaded:
            _restaurants = None
            _load_error = "Restaurant dataset is empty"
            logger.error(_load_error)
            return False

        _restaurants = loaded
        _load_error = None
        return True


def get_restaurants() -> list[Restaurant]:
    global _restaurants
    if _restaurants is None:
        try_load_restaurants()
    if _restaurants is None:
        raise StoreUnavailableError(
            _load_error or "Restaurant data is not available"
        )
    return _restaurants


def reset_restaurants_cache() -> None:
    """Clear the in-memory cache (useful in tests)."""
    global _restaurants, _load_error
    with _lock:
        _restaurants = None
        _load_error = None
