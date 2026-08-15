"""Unit tests for restaurant filter engine."""

import pytest

from src.data.filter import (
    describe_active_filters,
    filter_restaurants,
    get_available_cuisines,
    get_available_locations,
)
from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant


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
            votes=100,
        ),
        Restaurant(
            id="2",
            name="Budget Chinese",
            location="bangalore",
            locality="btm",
            cuisine="chinese, fast food",
            rating=3.8,
            cost_for_two=300,
            budget_tier="low",
            votes=50,
        ),
        Restaurant(
            id="3",
            name="Fine Dining",
            location="bangalore",
            locality="koramangala",
            cuisine="continental",
            rating=4.8,
            cost_for_two=2000,
            budget_tier="high",
            votes=200,
        ),
        Restaurant(
            id="4",
            name="Unrated Cafe",
            location="bangalore",
            locality="hsr",
            cuisine="cafe",
            rating=None,
            cost_for_two=500,
            budget_tier="medium",
            votes=10,
        ),
        Restaurant(
            id="5",
            name="Delhi Spot",
            location="delhi",
            locality="connaught place",
            cuisine="north indian",
            rating=4.2,
            cost_for_two=600,
            budget_tier="medium",
            votes=80,
        ),
        Restaurant(
            id="6",
            name="Unknown Cost",
            location="bangalore",
            locality="jayanagar",
            cuisine="italian",
            rating=4.0,
            cost_for_two=None,
            budget_tier=None,
            votes=20,
        ),
    ]


def test_filter_by_location_case_insensitive(sample_restaurants):
    prefs = UserPreferences(location="Bangalore", budget="medium")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert len(results) == 2
    assert all(restaurant.location == "bangalore" for restaurant in results)
    assert results[0].name == "Italian Place"


def test_filter_by_locality_partial_match(sample_restaurants):
    prefs = UserPreferences(location="indira", budget="medium")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert len(results) == 1
    assert results[0].name == "Italian Place"


def test_filter_by_cuisine_partial_match(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="medium", cuisine="Ital")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert len(results) == 1
    assert results[0].name == "Italian Place"


def test_filter_min_rating_excludes_null(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="medium", min_rating=4.0)
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert all(restaurant.rating is not None and restaurant.rating >= 4.0 for restaurant in results)
    assert all(restaurant.name != "Unrated Cafe" for restaurant in results)


def test_filter_by_budget_excludes_unknown_cost(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="medium", cuisine="italian")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert len(results) == 1
    assert results[0].name == "Italian Place"


def test_filter_returns_empty_for_impossible_combo(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="low", min_rating=5.0)
    results = filter_restaurants(prefs, sample_restaurants)

    assert results == []


def test_filter_caps_candidates(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="medium")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=1)

    assert len(results) == 1


def test_filter_sorts_by_rating_then_votes(sample_restaurants):
    prefs = UserPreferences(location="bangalore", budget="high")
    results = filter_restaurants(prefs, sample_restaurants, max_candidates=10)

    assert len(results) == 1
    assert results[0].name == "Fine Dining"


def test_filter_on_empty_dataset():
    prefs = UserPreferences(location="bangalore", budget="medium")
    results = filter_restaurants(prefs, [])

    assert results == []


def test_get_available_locations(sample_restaurants):
    locations = get_available_locations(sample_restaurants)

    assert locations == ["bangalore", "delhi"]


def test_get_available_cuisines_without_location(sample_restaurants):
    cuisines = get_available_cuisines(sample_restaurants)

    assert "italian" in cuisines
    assert "chinese" in cuisines
    assert "north indian" in cuisines


def test_get_available_cuisines_scoped_to_location(sample_restaurants):
    cuisines = get_available_cuisines(sample_restaurants, "bangalore")

    assert "italian" in cuisines
    assert "north indian" not in cuisines


def test_describe_active_filters():
    prefs = UserPreferences(
        location="Bangalore",
        budget="medium",
        cuisine="Italian",
        min_rating=4.0,
    )

    filters = describe_active_filters(prefs)

    assert filters == [
        "location:Bangalore",
        "budget:medium",
        "cuisine:Italian",
        "min_rating:4.0",
    ]
