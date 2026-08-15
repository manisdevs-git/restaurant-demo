"""Unit tests for user preferences validation."""

import pytest
from pydantic import ValidationError

from src.models.preferences import UserPreferences


def test_valid_preferences():
    prefs = UserPreferences(location="Bangalore", budget="medium", cuisine="Italian", min_rating=4.0)
    assert prefs.location == "Bangalore"
    assert prefs.budget == "medium"


def test_missing_location_raises():
    with pytest.raises(ValidationError):
        UserPreferences(location="", budget="medium")


def test_invalid_budget_raises():
    with pytest.raises(ValidationError):
        UserPreferences(location="Bangalore", budget="cheap")  # type: ignore[arg-type]


def test_min_rating_out_of_range_raises():
    with pytest.raises(ValidationError):
        UserPreferences(location="Bangalore", budget="medium", min_rating=6.0)


def test_ignores_extra_fields():
    prefs = UserPreferences(location="Bangalore", budget="low", unexpected="ignored")  # type: ignore[call-arg]
    assert prefs.location == "Bangalore"
