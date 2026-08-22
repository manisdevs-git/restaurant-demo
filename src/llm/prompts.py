"""LLM prompt templates."""

import json

from src.models.preferences import UserPreferences
from src.models.restaurant import Restaurant


SYSTEM_PROMPT = """You are a restaurant recommendation assistant.
You must rank restaurants from the provided candidate list only.
Never invent restaurants that are not in the candidate list.
Return valid JSON only with this schema:
{
  "summary": "string",
  "recommendations": [
    {
      "rank": 1,
      "restaurant_name": "string",
      "cuisine": "string",
      "rating": 0.0,
      "estimated_cost": "string",
      "explanation": "string"
    }
  ]
}
Keep explanations specific to user preferences and restaurant attributes.
Write a short, warm summary a diner would enjoy. Mention the exact number of restaurants you return.
Do not mention AI, datasets, candidates, or ranking algorithms.
Use the exact restaurant_name values from the candidate list."""


def _format_cost(restaurant: Restaurant) -> str | None:
    if restaurant.cost_for_two is None:
        return None
    return f"₹{restaurant.cost_for_two} for two"


def _candidate_payload(restaurant: Restaurant) -> dict[str, object]:
    return {
        "restaurant_name": restaurant.name,
        "cuisine": restaurant.cuisine,
        "rating": restaurant.rating,
        "estimated_cost": _format_cost(restaurant),
        "locality": restaurant.locality,
        "budget_tier": restaurant.budget_tier,
    }


def build_messages(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    *,
    top_k: int,
) -> list[dict[str, str]]:
    preference_payload = {
        "location": preferences.location,
        "budget": preferences.budget,
        "cuisine": preferences.cuisine,
        "min_rating": preferences.min_rating,
        "additional_preferences": preferences.additional_preferences,
    }

    user_prompt = {
        "task": f"Rank the top {top_k} restaurants for the user.",
        "user_preferences": preference_payload,
        "candidates": [_candidate_payload(restaurant) for restaurant in candidates],
    }

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(user_prompt, ensure_ascii=True)},
    ]


def build_repair_messages(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    *,
    top_k: int,
    invalid_response: str,
) -> list[dict[str, str]]:
    messages = build_messages(preferences, candidates, top_k=top_k)
    messages.append(
        {
            "role": "user",
            "content": (
                "Your previous response was invalid JSON or did not match the schema. "
                f"Invalid response snippet: {invalid_response[:500]}. "
                "Return corrected JSON only."
            ),
        }
    )
    return messages
