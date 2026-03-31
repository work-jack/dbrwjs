from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# --- User ---


class UserResponse(BaseModel):
    id: UUID
    nickname: str
    provider: str
    review_count: int = 0
    saved_count: int = 0
    children: list["ChildResponse"] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    nickname: str = Field(..., min_length=2, max_length=20)


class UserBriefResponse(BaseModel):
    id: UUID
    nickname: str

    model_config = {"from_attributes": True}


# --- Child ---


class ChildResponse(BaseModel):
    id: UUID
    nickname: str | None = None
    birth_year: int
    age: int
    grade: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChildCreateRequest(BaseModel):
    nickname: str | None = Field(default=None, min_length=2, max_length=20)
    birth_year: int = Field(..., ge=2010, le=2026)
    grade: str | None = None


class ChildUpdateRequest(BaseModel):
    nickname: str | None = Field(default=None, min_length=2, max_length=20)
    birth_year: int = Field(..., ge=2010, le=2026)
    grade: str | None = None


# --- Bookmark ---


class BookmarkResponse(BaseModel):
    id: UUID
    name: str
    categories: list["BookmarkCategoryResponse"] = []
    rating_avg: float
    review_count: int
    address: str
    thumbnail_url: str | None = None
    saved_at: datetime

    model_config = {"from_attributes": True}


class BookmarkCategoryResponse(BaseModel):
    slug: str
    name: str

    model_config = {"from_attributes": True}
