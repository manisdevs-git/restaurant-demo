"""Recommendation response models."""

from pydantic import BaseModel, Field


class Recommendation(BaseModel):
    rank: int = Field(ge=1)
    restaurant_name: str
    cuisine: str
    rating: float | None = None
    estimated_cost: str | None = None
    explanation: str


class RecommendationMetadata(BaseModel):
    candidate_count: int
    filters_applied: list[str]
    llm_used: bool
    fallback_reason: str | None = None
    suggestions: list[str] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    summary: str
    recommendations: list[Recommendation]
    metadata: RecommendationMetadata

    model_config = {"frozen": True}


class LLMRecommendationPayload(BaseModel):
    """Schema expected from the LLM JSON response."""

    summary: str
    recommendations: list[Recommendation]
