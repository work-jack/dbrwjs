from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class SurveyRequest(BaseModel):
    child_id: UUID
    interests: list[str] = Field(..., min_length=1, max_length=3)
    concerns: list[str] = Field(..., min_length=1, max_length=3)


class CategoryRecommendation(BaseModel):
    slug: str
    name: str
    reason: str


class RecommendationResponse(BaseModel):
    id: UUID
    child_id: UUID
    child_age: int
    child_grade: str | None = None
    interests: list[str]
    concerns: list[str]
    recommended_categories: list[CategoryRecommendation]
    advice: str
    created_at: datetime
    can_retry: bool = False
    retry_available_at: str | None = None

    model_config = {"from_attributes": True}
