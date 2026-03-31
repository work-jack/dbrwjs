from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# --- Category ---


class CategoryResponse(BaseModel):
    slug: str
    name: str
    icon_url: str | None = None

    model_config = {"from_attributes": True}


# --- Search Params ---


class AcademySearchParams(BaseModel):
    q: str | None = None
    category: str | None = None
    age_min: int | None = None
    age_max: int | None = None
    lat: float | None = None
    lng: float | None = None
    radius: int = Field(default=3000, le=10000)
    sort: str = "distance_asc"
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=50)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


class AcademyMapParams(BaseModel):
    lat: float
    lng: float
    radius: int = Field(default=3000, le=10000)
    category: str | None = None
    age_min: int | None = None
    age_max: int | None = None


# --- Response Models ---


class AcademyListItem(BaseModel):
    id: UUID
    name: str
    categories: list[CategoryResponse] = []
    rating_avg: float
    review_count: int
    age_range: str | None = None
    monthly_cost: int | None = None
    cost_label: str | None = None
    address: str
    lat: float
    lng: float
    distance_m: int | None = None
    phone: str | None = None
    thumbnail_url: str | None = None

    model_config = {"from_attributes": True}


class ReviewBrief(BaseModel):
    id: UUID
    user_nickname: str | None = None
    rating: int
    content: str
    photos: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class CostDetail(BaseModel):
    monthly_cost: int | None = None
    sessions_per_week: int | None = None
    label: str | None = None


class OperationDetail(BaseModel):
    hours: str | None = None
    target: str | None = None
    capacity: str | None = None


class AcademyDetail(BaseModel):
    id: UUID
    name: str
    categories: list[CategoryResponse] = []
    description: str | None = None
    rating_avg: float
    review_count: int
    age_range: str | None = None
    address: str
    lat: float
    lng: float
    phone: str | None = None
    images: list[str] = []
    cost: CostDetail | None = None
    operation: OperationDetail | None = None
    has_trial_class: bool = False
    recent_reviews: list[ReviewBrief] = []
    is_saved: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class AcademyMapItem(BaseModel):
    id: UUID
    name: str
    category_slugs: list[str] = []
    rating_avg: float
    lat: float
    lng: float

    model_config = {"from_attributes": True}


class AcademyMapResponse(BaseModel):
    items: list[AcademyMapItem]
    count: int


class PopularAcademyItem(BaseModel):
    id: UUID
    name: str
    categories: list[CategoryResponse] = []
    rating_avg: float
    review_count: int
    distance_m: int | None = None
    thumbnail_url: str | None = None

    model_config = {"from_attributes": True}


class SaveToggleResponse(BaseModel):
    is_saved: bool
