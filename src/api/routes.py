"""API route handlers."""

from fastapi import APIRouter, Query

from src.api.schemas import (
    CuisinesResponse,
    FilterRequest,
    FilterResponse,
    LocationsResponse,
    RecommendationRequest,
    RecommendationResponseModel,
)
from src.services.recommendation_service import get_recommendations
from src.data.filter import (
    describe_active_filters,
    filter_restaurants,
    get_available_cuisines,
    get_available_locations,
)
from src.services.restaurant_store import get_restaurants

router = APIRouter()


def _build_suggestions(
    preferences: FilterRequest,
    restaurants: list,
) -> list[str]:
    suggestions: list[str] = []

    if preferences.cuisine:
        available = get_available_cuisines(restaurants, preferences.location)
        similar = [cuisine for cuisine in available if preferences.cuisine.lower() in cuisine.lower()]
        if similar:
            suggestions.append(f"Available cuisines in {preferences.location}: {', '.join(similar[:5])}")
        else:
            suggestions.append("Try a different cuisine")

    if preferences.min_rating is not None:
        suggestions.append("Try lowering minimum rating")

    suggestions.append("Try a different budget tier")
    return suggestions


@router.get("/metadata/locations", response_model=LocationsResponse)
def list_locations() -> LocationsResponse:
    locations = get_available_locations(get_restaurants())
    return LocationsResponse(locations=locations)


@router.get("/metadata/cuisines", response_model=CuisinesResponse)
def list_cuisines(
    location: str | None = Query(default=None, description="Optional location scope"),
) -> CuisinesResponse:
    cuisines = get_available_cuisines(get_restaurants(), location)
    return CuisinesResponse(cuisines=cuisines, location=location)


@router.post("/filter", response_model=FilterResponse)
def filter_restaurants_endpoint(request: FilterRequest) -> FilterResponse:
    restaurants = get_restaurants()
    candidates = filter_restaurants(request, restaurants)
    filters_applied = describe_active_filters(request)

    suggestions: list[str] = []
    if not candidates:
        suggestions = _build_suggestions(request, restaurants)

    return FilterResponse(
        candidate_count=len(candidates),
        filters_applied=filters_applied,
        candidates=candidates,
        suggestions=suggestions,
    )


@router.post("/recommendations", response_model=RecommendationResponseModel)
def recommend_restaurants(request: RecommendationRequest) -> RecommendationResponseModel:
    return get_recommendations(request)
