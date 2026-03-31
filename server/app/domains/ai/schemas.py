from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class SurveyRequest(BaseModel):
    child_id: UUID
    # Step 2: 아이 성향
    child_gender: str | None = None  # "남" | "여"
    child_personality: list[str] = []  # max 2
    learning_style: str | None = None
    # Step 3: 관심 분야
    interests: list[str] = Field(..., min_length=1, max_length=3)
    # Step 4: 고민/목표
    concerns: list[str] = Field(..., min_length=1, max_length=3)
    # Step 5: 부모 성향
    education_priority: str | None = None
    preferred_style: str | None = None
    budget_range: str | None = None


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
