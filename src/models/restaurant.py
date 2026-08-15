"""Restaurant domain model."""

from typing import Literal

from pydantic import BaseModel, Field

BudgetTier = Literal["low", "medium", "high"]


class Restaurant(BaseModel):
    id: str
    name: str
    location: str
    locality: str | None = None
    cuisine: str
    rating: float | None = None
    cost_for_two: int | None = None
    budget_tier: BudgetTier | None = None
    address: str | None = None
    url: str | None = None
    rest_type: str | None = None
    votes: int | None = None

    model_config = {"frozen": True}
