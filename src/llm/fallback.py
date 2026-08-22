"""Rule-based fallback when LLM is unavailable."""

from src.config import settings
from src.data.filter import describe_active_filters
from src.models.preferences import UserPreferences
from src.models.recommendation import Recommendation, RecommendationMetadata, RecommendationResponse
from src.models.restaurant import Restaurant


def _format_cost(restaurant: Restaurant) -> str | None:
    if restaurant.cost_for_two is None:
        return None
    return f"₹{restaurant.cost_for_two} for two"


def _template_explanation(preferences: UserPreferences, restaurant: Restaurant) -> str:
    place = restaurant.locality or preferences.location
    cuisine = restaurant.cuisine or "restaurant"
    if restaurant.rating is not None:
        lead = f"{restaurant.name} is a {restaurant.rating:.1f}-star {cuisine} spot in {place}"
    else:
        lead = f"{restaurant.name} is a {cuisine} spot in {place}"
    if restaurant.cost_for_two is not None:
        lead += f", around ₹{restaurant.cost_for_two} for two"
    if preferences.additional_preferences:
        lead += f". It may suit someone looking for {preferences.additional_preferences}"
    return lead + "."


def build_fallback_recommendations(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    *,
    candidate_count: int,
    fallback_reason: str,
    suggestions: list[str] | None = None,
) -> RecommendationResponse:
    top_candidates = candidates[: settings.top_k]
    recommendations: list[Recommendation] = []

    for index, restaurant in enumerate(top_candidates, start=1):
        recommendations.append(
            Recommendation(
                rank=index,
                restaurant_name=restaurant.name,
                cuisine=restaurant.cuisine,
                rating=restaurant.rating,
                estimated_cost=_format_cost(restaurant),
                explanation=_template_explanation(preferences, restaurant),
            )
        )

    summary = (
        "Showing top-rated matches based on your filters "
        "(AI explanations unavailable)."
        if recommendations
        else "No restaurants matched your criteria."
    )

    return RecommendationResponse(
        summary=summary,
        recommendations=recommendations,
        metadata=RecommendationMetadata(
            candidate_count=candidate_count,
            filters_applied=describe_active_filters(preferences),
            llm_used=False,
            fallback_reason=fallback_reason,
            suggestions=suggestions or [],
        ),
    )
