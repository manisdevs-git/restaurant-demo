"""API request/response schemas."""

from pydantic import BaseModel

from src.models.preferences import UserPreferences
from src.models.recommendation import RecommendationResponse
from src.models.restaurant import Restaurant


class FilterRequest(UserPreferences):
    """Request body for the filter endpoint."""


class RecommendationRequest(UserPreferences):
    """Request body for the recommendations endpoint."""


class FilterResponse(BaseModel):
    candidate_count: int
    filters_applied: list[str]
    candidates: list[Restaurant]
    suggestions: list[str] = []


class LocationsResponse(BaseModel):
    locations: list[str]


class CuisinesResponse(BaseModel):
    cuisines: list[str]
    location: str | None = None


class RecommendationResponseModel(RecommendationResponse):
    """API response model for recommendations."""

