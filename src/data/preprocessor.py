"""Dataset cleaning and normalization."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd

from src.models.restaurant import BudgetTier, Restaurant

LOCATION_ALIASES: dict[str, str] = {
    "bengaluru": "bangalore",
    "bengalore": "bangalore",
    "banglore": "bangalore",
}

BUDGET_LOW_MAX = 400
BUDGET_MEDIUM_MAX = 1000

RAW_NAME_COLUMN = "name"
RAW_ADDRESS_COLUMN = "address"
RAW_LOCATION_COLUMN = "location"
RAW_CUISINES_COLUMN = "cuisines"
RAW_RATE_COLUMN = "rate"
RAW_COST_COLUMN = "approx_cost(for two people)"
RAW_URL_COLUMN = "url"
RAW_REST_TYPE_COLUMN = "rest_type"
RAW_VOTES_COLUMN = "votes"


def fix_mojibake(value: str) -> str:
    text = value
    for _ in range(3):
        if "Ã" not in text and "Â" not in text:
            break
        try:
            text = text.encode("latin-1").decode("utf-8")
        except (UnicodeDecodeError, UnicodeEncodeError):
            break
    return " ".join(text.replace("\xa0", " ").split())


def normalize_text(value: str | None) -> str:
    if value is None or not isinstance(value, str):
        return ""
    return " ".join(value.strip().split()).lower()


def normalize_location(city: str | None) -> str:
    normalized = normalize_text(city)
    if not normalized:
        return ""
    return LOCATION_ALIASES.get(normalized, normalized)


def parse_rating(value: Any) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        rating = float(value)
        return rating if 0 <= rating <= 5 else None

    text = str(value).strip()
    if not text or text == "-":
        return None

    match = re.search(r"(\d+(?:\.\d+)?)", text)
    if not match:
        return None

    rating = float(match.group(1))
    return rating if 0 <= rating <= 5 else None


def parse_cost(value: Any) -> int | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        cost = int(value)
        return cost if cost > 0 else None

    text = str(value).strip()
    if not text or text == "-":
        return None

    cleaned = text.replace("₹", "").replace(",", "").strip()
    range_match = re.match(r"(\d+)\s*[-–]\s*(\d+)", cleaned)
    if range_match:
        return int(range_match.group(1))

    digits = re.search(r"(\d+)", cleaned)
    if not digits:
        return None

    cost = int(digits.group(1))
    return cost if cost > 0 else None


def derive_budget_tier(cost: int | None) -> BudgetTier | None:
    if cost is None:
        return None
    if cost <= BUDGET_LOW_MAX:
        return "low"
    if cost <= BUDGET_MEDIUM_MAX:
        return "medium"
    return "high"


BANGALORE_TOKENS = ("bangalore", "bengaluru", "banglore", "bengalore")


def extract_city_from_address(address: str | None) -> str:
    if not address or not isinstance(address, str):
        return ""

    address_lower = address.lower()
    for token in BANGALORE_TOKENS:
        if token in address_lower:
            return "bangalore"

    parts = [part.strip() for part in address.split(",") if part.strip()]
    if parts:
        return normalize_location(parts[-1])

    return ""


def _parse_votes(value: Any) -> int | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        votes = int(value)
    except (TypeError, ValueError):
        return None
    return votes if votes >= 0 else None


def preprocess_row(row: dict[str, Any], index: int) -> Restaurant | None:
    name = row.get(RAW_NAME_COLUMN)
    if not name or not str(name).strip():
        return None
    name = fix_mojibake(str(name).strip())

    city = extract_city_from_address(row.get(RAW_ADDRESS_COLUMN))
    locality = normalize_text(row.get(RAW_LOCATION_COLUMN)) or None
    cuisine = normalize_text(str(row.get(RAW_CUISINES_COLUMN, "") or ""))

    rating = parse_rating(row.get(RAW_RATE_COLUMN))
    cost = parse_cost(row.get(RAW_COST_COLUMN))
    budget_tier = derive_budget_tier(cost)

    address = row.get(RAW_ADDRESS_COLUMN)
    url = row.get(RAW_URL_COLUMN)
    rest_type = row.get(RAW_REST_TYPE_COLUMN)

    return Restaurant(
        id=str(index),
        name=str(name).strip(),
        location=city,
        locality=locality,
        cuisine=cuisine,
        rating=rating,
        cost_for_two=cost,
        budget_tier=budget_tier,
        address=str(address).strip() if address else None,
        url=str(url).strip() if url else None,
        rest_type=str(rest_type).strip() if rest_type else None,
        votes=_parse_votes(row.get(RAW_VOTES_COLUMN)),
    )


def preprocess_dataframe(df: pd.DataFrame) -> list[Restaurant]:
    restaurants: list[Restaurant] = []

    for index, row in df.iterrows():
        restaurant = preprocess_row(row.to_dict(), int(index))
        if restaurant and restaurant.name and restaurant.location:
            restaurants.append(restaurant)

    if not restaurants:
        raise ValueError("No valid restaurant records after preprocessing")

    return restaurants


def restaurants_to_dataframe(restaurants: list[Restaurant]) -> pd.DataFrame:
    dataframe = pd.DataFrame([restaurant.model_dump() for restaurant in restaurants])
    return dataframe.astype(
        {
            "locality": "string",
            "address": "string",
            "url": "string",
            "rest_type": "string",
            "budget_tier": "string",
        }
    )


def _clean_record(record: dict[str, Any]) -> dict[str, Any]:
    cleaned: dict[str, Any] = {}
    for key, value in record.items():
        if value is None or (isinstance(value, float) and pd.isna(value)):
            cleaned[key] = None
        else:
            cleaned[key] = value
    return cleaned


def dataframe_to_restaurants(dataframe: pd.DataFrame) -> list[Restaurant]:
    records = dataframe.to_dict(orient="records")
    restaurants: list[Restaurant] = []
    for record in records:
        cleaned = _clean_record(record)
        if isinstance(cleaned.get("name"), str):
            cleaned["name"] = fix_mojibake(cleaned["name"])
        restaurants.append(Restaurant(**cleaned))
    return restaurants
