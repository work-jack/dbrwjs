from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class BlogReviewCreateRequest(BaseModel):
    blog_url: str = Field(..., min_length=10, max_length=2000)


class BlogReviewResponse(BaseModel):
    id: UUID
    academy_id: UUID
    blog_url: str
    blog_title: str | None = None
    blog_summary: str | None = None
    blog_source: str | None = None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class BlogReviewAdminAction(BaseModel):
    status: str = Field(..., pattern=r"^(approved|rejected)$")
    admin_note: str | None = None
    blog_title: str | None = None
    blog_summary: str | None = None


class BlogReviewAdminListItem(BaseModel):
    id: UUID
    academy_id: UUID
    academy_name: str
    blog_url: str
    blog_title: str | None = None
    blog_summary: str | None = None
    blog_source: str | None = None
    status: str
    admin_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
