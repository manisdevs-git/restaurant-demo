"""Unit tests for dataset preprocessing."""

import pandas as pd
import pytest

from src.data.preprocessor import (
    derive_budget_tier,
    extract_city_from_address,
    fix_mojibake,
    normalize_location,
    parse_cost,
    parse_rating,
    preprocess_dataframe,
    preprocess_row,
)
from src.models.restaurant import Restaurant


def test_parse_cost_with_rupee_symbol():
    assert parse_cost("₹800") == 800


def test_parse_cost_range_takes_lower_bound():
    assert parse_cost("300-500") == 300


def test_parse_cost_invalid_returns_none():
    assert parse_cost("-") is None
    assert parse_cost("") is None


def test_parse_cost_integer_input():
    assert parse_cost(650) == 650


def test_parse_rating_fraction():
    assert parse_rating("4.5/5") == 4.5


def test_parse_rating_missing_returns_none():
    assert parse_rating(None) is None
    assert parse_rating("-") is None


def test_budget_tier_low():
    assert derive_budget_tier(200) == "low"
    assert derive_budget_tier(400) == "low"


def test_budget_tier_medium():
    assert derive_budget_tier(401) == "medium"
    assert derive_budget_tier(1000) == "medium"


def test_budget_tier_high():
    assert derive_budget_tier(2000) == "high"


def test_budget_tier_none():
    assert derive_budget_tier(None) is None


def test_normalize_location_alias():
    assert normalize_location("Bengaluru") == "bangalore"
    assert normalize_location("Banglore") == "bangalore"


def test_extract_city_from_address_finds_bangalore_in_parts():
    address = "942, 21st Main Road, 2nd Stage, Banashankari, Bangalore"
    assert extract_city_from_address(address) == "bangalore"


def test_extract_city_from_address_finds_bangalore_anywhere_in_address():
    address = "2274/b 9th cross, Rajajinagar, Bangalore 560010"
    assert extract_city_from_address(address) == "bangalore"


def test_extract_city_from_address_handles_bengaluru():
    address = "Some Street, Bengaluru"
    assert extract_city_from_address(address) == "bangalore"


def test_preprocess_row_maps_dataset_columns():
    row = {
        "name": "Jalsa",
        "address": "942, Banashankari, Bangalore",
        "location": "Banashankari",
        "cuisines": "North Indian, Chinese",
        "rate": "4.1/5",
        "approx_cost(for two people)": "800",
        "url": "https://example.com",
        "rest_type": "Casual Dining",
        "votes": 775,
    }

    restaurant = preprocess_row(row, 0)

    assert isinstance(restaurant, Restaurant)
    assert restaurant.name == "Jalsa"
    assert restaurant.location == "bangalore"
    assert restaurant.locality == "banashankari"
    assert restaurant.cuisine == "north indian, chinese"
    assert restaurant.rating == 4.1
    assert restaurant.cost_for_two == 800
    assert restaurant.budget_tier == "medium"


def test_fix_mojibake_decodes_double_encoded_name():
    original = "Sant\u00e9"
    garbled = original.encode("utf-8").decode("latin-1").encode("utf-8").decode("latin-1")
    assert fix_mojibake(garbled) == original


def test_preprocess_row_skips_missing_name():
    row = {"name": "", "address": "Banashankari, Bangalore"}
    assert preprocess_row(row, 0) is None


def test_preprocess_dataframe_requires_valid_records():
    dataframe = pd.DataFrame(
        [
            {
                "name": "Valid Place",
                "address": "Indiranagar, Bangalore",
                "location": "Indiranagar",
                "cuisines": "Italian",
                "rate": "4.0/5",
                "approx_cost(for two people)": "500",
            }
        ]
    )

    restaurants = preprocess_dataframe(dataframe)

    assert len(restaurants) == 1
    assert restaurants[0].name == "Valid Place"


def test_preprocess_dataframe_raises_when_empty():
    dataframe = pd.DataFrame([{"name": "", "address": "Bangalore"}])

    with pytest.raises(ValueError, match="No valid restaurant records"):
        preprocess_dataframe(dataframe)


def test_dataframe_to_restaurants_handles_nullable_fields():
    dataframe = pd.DataFrame(
        [
            {
                "id": "0",
                "name": "Test Kitchen",
                "location": "bangalore",
                "locality": None,
                "cuisine": "italian",
                "rating": 4.0,
                "cost_for_two": None,
                "budget_tier": None,
                "address": None,
                "url": None,
                "rest_type": None,
                "votes": None,
            }
        ]
    )

    from src.data.preprocessor import dataframe_to_restaurants

    restaurants = dataframe_to_restaurants(dataframe)

    assert len(restaurants) == 1
    assert restaurants[0].locality is None
    assert restaurants[0].cost_for_two is None
