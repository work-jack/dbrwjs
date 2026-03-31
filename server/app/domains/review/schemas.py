from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# --- Review User/Academy brief ---


class ReviewUserBrief(BaseModel):
    id: UUID | None = None
    nickname: str | None = None

    model_config = {"from_attributes": True}


class ReviewAcademyBrief(BaseModel):
    id: UUID
    name: str
    category_slugs: list[str] = []

    model_config = {"from_attributes": True}


# --- Review Responses ---


class ReviewResponse(BaseModel):
    id: UUID
    user: ReviewUserBrief | None = None
    rating: int
    content: str
    child_age: int | None = None
    child_grade: str | None = None
    photos: list[str] = []
    comment_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ReviewWithAcademyResponse(BaseModel):
    id: UUID
    academy: ReviewAcademyBrief
    user: ReviewUserBrief | None = None
    rating: int
    content: str
    photos: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ReviewCreateResponse(BaseModel):
    id: UUID
    academy_id: UUID
    rating: int
    content: str
    child_age: int | None = None
    child_grade: str | None = None
    photos: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class AcademyReviewSummary(BaseModel):
    id: UUID
    name: str
    rating_avg: float
    review_count: int

    model_config = {"from_attributes": True}


# --- Request ---


class ReviewCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    content: str = Field(..., min_length=20, max_length=1000)
    child_age: int | None = Field(default=None, ge=0, le=20)
    child_grade: str | None = Field(default=None, max_length=20)


class ReviewUpdateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    content: str = Field(..., min_length=20, max_length=1000)
    child_age: int | None = Field(default=None, ge=0, le=20)
    child_grade: str | None = Field(default=None, max_length=20)


class ReviewReportRequest(BaseModel):
    reason: str = Field(..., min_length=10, max_length=500)


# --- Comment ---


class CommentCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)


class CommentResponse(BaseModel):
    id: UUID
    review_id: UUID
    user: ReviewUserBrief | None = None
    content: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
