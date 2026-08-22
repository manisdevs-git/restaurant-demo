"""Recommendation orchestration service."""

from __future__ import annotations

import logging
import re

from pydantic import ValidationError

from src.config import settings
from src.data.filter import describe_active_filters, filter_restaurants, get_available_cuisines
from src.llm.client import LLMError, generate_recommendation_json
from src.llm.fallback import _format_cost, _template_explanation, build_fallback_recommendations
from src.llm.prompts import build_messages, build_repair_messages
from src.models.preferences import UserPreferences
from src.models.recommendation import (
    LLMRecommendationPayload,
    Recommendation,
    RecommendationMetadata,
    RecommendationResponse,
)
from src.models.restaurant import Restaurant
from src.services.restaurant_store import get_restaurants

logger = logging.getLogger(__name__)


def _build_suggestions(preferences: UserPreferences, restaurants: list[Restaurant]) -> list[str]:
    suggestions: list[str] = []

    if preferences.cuisine:
        available = get_available_cuisines(restaurants, preferences.location)
        similar = [cuisine for cuisine in available if preferences.cuisine.lower() in cuisine.lower()]
        if similar:
            suggestions.append(
                f"Available cuisines in {preferences.location}: {', '.join(similar[:5])}"
            )
        else:
            suggestions.append("Try a different cuisine")

    if preferences.min_rating is not None:
        suggestions.append("Try lowering minimum rating")

    suggestions.append("Try a different budget tier")
    return suggestions


def _empty_response(
    preferences: UserPreferences,
    *,
    suggestions: list[str],
) -> RecommendationResponse:
    return RecommendationResponse(
        summary="No restaurants matched your criteria.",
        recommendations=[],
        metadata=RecommendationMetadata(
            candidate_count=0,
            filters_applied=describe_active_filters(preferences),
            llm_used=False,
            fallback_reason="No candidates after filtering",
            suggestions=suggestions,
        ),
    )


def _candidate_lookup(candidates: list[Restaurant]) -> dict[str, Restaurant]:
    return {restaurant.name.lower(): restaurant for restaurant in candidates}


def _validate_recommendations(
    payload: LLMRecommendationPayload,
    candidates: list[Restaurant],
    preferences: UserPreferences,
) -> list[Recommendation]:
    lookup = _candidate_lookup(candidates)
    validated: list[Recommendation] = []
    seen_names: set[str] = set()

    for item in sorted(payload.recommendations, key=lambda rec: rec.rank):
        key = item.restaurant_name.lower()
        if key not in lookup or key in seen_names:
            continue

        restaurant = lookup[key]
        seen_names.add(key)

        explanation = item.explanation.strip() if item.explanation else ""
        if not explanation:
            explanation = _template_explanation(preferences, restaurant)

        validated.append(
            Recommendation(
                rank=len(validated) + 1,
                restaurant_name=restaurant.name,
                cuisine=item.cuisine or restaurant.cuisine,
                rating=item.rating if item.rating is not None else restaurant.rating,
                estimated_cost=item.estimated_cost or _format_cost(restaurant),
                explanation=explanation,
            )
        )

    return validated


def _pad_recommendations(
    recommendations: list[Recommendation],
    candidates: list[Restaurant],
    preferences: UserPreferences,
) -> list[Recommendation]:
    if len(recommendations) >= settings.top_k:
        return recommendations[: settings.top_k]

    used_names = {item.restaurant_name.lower() for item in recommendations}
    padded = list(recommendations)

    for restaurant in candidates:
        if restaurant.name.lower() in used_names:
            continue
        padded.append(
            Recommendation(
                rank=len(padded) + 1,
                restaurant_name=restaurant.name,
                cuisine=restaurant.cuisine,
                rating=restaurant.rating,
                estimated_cost=_format_cost(restaurant),
                explanation=_template_explanation(preferences, restaurant),
            )
        )
        if len(padded) >= settings.top_k:
            break

    return padded


def _align_summary_count(summary: str, count: int) -> str:
    if not summary or count < 1:
        return summary
    updated = re.sub(r"\btop\s+\d+\b", f"top {count}", summary, flags=re.IGNORECASE)
    return re.sub(
        r"\b\d+\s+(?:[\w-]+\s+)?restaurant recommendations?\b",
        f"{count} restaurant recommendation{'s' if count != 1 else ''}",
        updated,
        flags=re.IGNORECASE,
    )


def _build_llm_response(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    payload: LLMRecommendationPayload,
    validated: list[Recommendation],
) -> RecommendationResponse:
    recommendations = _pad_recommendations(validated, candidates, preferences)

    return RecommendationResponse(
        summary=_align_summary_count(payload.summary, len(recommendations)),
        recommendations=recommendations,
        metadata=RecommendationMetadata(
            candidate_count=len(candidates),
            filters_applied=describe_active_filters(preferences),
            llm_used=True,
        ),
    )


def _attempt_llm_recommendations(
    preferences: UserPreferences,
    candidates: list[Restaurant],
    messages: list[dict[str, str]] | None = None,
) -> RecommendationResponse:
    prompt_messages = messages or build_messages(
        preferences, candidates, top_k=settings.top_k
    )
    raw_payload = generate_recommendation_json(prompt_messages)
    payload = LLMRecommendationPayload.model_validate(raw_payload)
    validated = _validate_recommendations(payload, candidates, preferences)

    if not validated:
        raise LLMError("LLM response did not contain valid candidate restaurants")

    return _build_llm_response(preferences, candidates, payload, validated)


def get_recommendations(
    preferences: UserPreferences,
    restaurants: list[Restaurant] | None = None,
) -> RecommendationResponse:
    """Filter candidates and produce ranked recommendations with explanations."""
    restaurant_data = restaurants if restaurants is not None else get_restaurants()
    candidates = filter_restaurants(preferences, restaurant_data)
    logger.info(
        "Recommendation request for location=%s budget=%s cuisine=%s min_rating=%s -> %d candidates",
        preferences.location,
        preferences.budget,
        preferences.cuisine,
        preferences.min_rating,
        len(candidates),
    )

    if not candidates:
        logger.info("No candidates matched filters; skipping LLM call")
        return _empty_response(
            preferences,
            suggestions=_build_suggestions(preferences, restaurant_data),
        )

    try:
        response = _attempt_llm_recommendations(preferences, candidates)
        logger.info("LLM recommendations generated successfully")
        return response
    except (LLMError, ValidationError) as exc:
        logger.warning("LLM recommendation failed, attempting repair or fallback: %s", exc)

        invalid_response = ""
        if isinstance(exc, LLMError) and exc.raw_content:
            invalid_response = exc.raw_content
        elif isinstance(exc, ValidationError):
            invalid_response = exc.errors().__repr__()

        try:
            repair_messages = build_repair_messages(
                preferences,
                candidates,
                top_k=settings.top_k,
                invalid_response=invalid_response or str(exc),
            )
            return _attempt_llm_recommendations(
                preferences, candidates, messages=repair_messages
            )
        except (LLMError, ValidationError) as repair_exc:
            logger.warning("LLM repair attempt failed, using fallback: %s", repair_exc)
            fallback = build_fallback_recommendations(
                preferences,
                candidates,
                candidate_count=len(candidates),
                fallback_reason=str(repair_exc),
            )
            logger.info("Returning %d fallback recommendations", len(fallback.recommendations))
            return fallback
