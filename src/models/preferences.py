"""User preferences model."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from src.models.restaurant import BudgetTier


class UserPreferences(BaseModel):
    location: str = Field(min_length=1, description="City or locality to search in")
    budget: BudgetTier
    cuisine: str | None = None
    min_rating: float | None = Field(default=None, ge=0.0, le=5.0)
    additional_preferences: str | None = Field(default=None, max_length=2000)

    model_config = {"str_strip_whitespace": True, "extra": "ignore"}

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("location is required")
        return value.strip()

    @field_validator("cuisine", "additional_preferences", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    @field_validator("additional_preferences")
    @classmethod
    def truncate_additional_preferences(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value[:2000]
