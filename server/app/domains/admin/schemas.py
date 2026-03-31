from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# --- Dashboard ---


class RecentStats(BaseModel):
    new_academies_7d: int = 0
    new_reviews_7d: int = 0
    new_users_7d: int = 0


class DashboardResponse(BaseModel):
    total_academies: int = 0
    total_reviews: int = 0
    total_users: int = 0
    pending_requests: int = 0
    reported_reviews: int = 0
    recent_stats: RecentStats = RecentStats()


# --- Academy Management ---


class AdminAcademyCategoryItem(BaseModel):
    slug: str
    name: str

    model_config = {"from_attributes": True}


class AdminAcademyListItem(BaseModel):
    id: UUID
    name: str
    categories: list[AdminAcademyCategoryItem] = []
    status: str
    address: str
    phone: str | None = None
    rating_avg: float = 0.0
    review_count: int = 0
    source: str = "manual"
    trust_score: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AdminAcademyUpdateRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    address_detail: str | None = None
    phone: str | None = None
    website: str | None = None
    operating_hours: str | None = None
    target_ages: str | None = None
    capacity: str | None = None
    age_min: int | None = None
    age_max: int | None = None
    cost_info: str | None = None
    monthly_cost_min: int | None = None
    monthly_cost_max: int | None = None
    status: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    category_slugs: list[str] | None = None


class AdminAcademyDetailResponse(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    address: str
    address_detail: str | None = None
    phone: str | None = None
    website: str | None = None
    operating_hours: str | None = None
    target_ages: str | None = None
    capacity: str | None = None
    age_min: int | None = None
    age_max: int | None = None
    cost_info: str | None = None
    monthly_cost_min: int | None = None
    monthly_cost_max: int | None = None
    latitude: float
    longitude: float
    status: str
    source: str
    trust_score: int = 0
    rating_avg: float = 0.0
    review_count: int = 0
    categories: list[AdminAcademyCategoryItem] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Review Management ---


class AdminReviewUser(BaseModel):
    id: UUID
    nickname: str

    model_config = {"from_attributes": True}


class AdminReviewAcademy(BaseModel):
    id: UUID
    name: str

    model_config = {"from_attributes": True}


class AdminReviewListItem(BaseModel):
    id: UUID
    academy: AdminReviewAcademy
    user: AdminReviewUser | None = None
    rating: int
    content: str
    status: str
    report_count: int = 0
    admin_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminReviewStatusUpdate(BaseModel):
    status: str = Field(..., pattern=r"^(visible|hidden|deleted|cleared)$")
    admin_note: str | None = None


# --- Business Request Management ---


class BusinessRequestListItem(BaseModel):
    id: UUID
    request_type: str
    status: str
    academy_id: UUID | None = None
    academy_name: str | None = None
    requester_name: str
    requester_phone: str
    requester_email: str | None = None
    admin_note: str | None = None
    request_data: dict = {}
    request_reason: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class BusinessRequestAction(BaseModel):
    status: str = Field(..., pattern=r"^(approved|rejected)$")
    admin_note: str | None = None
