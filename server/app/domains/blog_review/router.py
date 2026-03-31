from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_current_user_required, get_db
from app.domains.blog_review import service
from app.domains.blog_review.schemas import BlogReviewAdminAction, BlogReviewCreateRequest

router = APIRouter(prefix="/api/v1", tags=["blog-reviews"])


@router.get("/academies/{academy_id}/blog-reviews")
async def get_blog_reviews(
    academy_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    items = await service.get_approved_blog_reviews(db, academy_id)
    return {"success": True, "data": {"items": items}, "message": ""}


@router.post("/academies/{academy_id}/blog-reviews", status_code=201)
async def submit_blog_review(
    academy_id: UUID,
    body: BlogReviewCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.submit_blog_review(db, academy_id, current_user["id"], body)
    return {"success": True, "data": data, "message": "블로그 후기가 등록되었습니다. 관리자 승인 후 노출됩니다."}


@router.get("/admin/blog-reviews")
async def get_pending_blog_reviews(
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items = await service.get_pending_blog_reviews(db)
    return {"success": True, "data": {"items": items}, "message": ""}


@router.patch("/admin/blog-reviews/{review_id}")
async def admin_action_blog_review(
    review_id: UUID,
    body: BlogReviewAdminAction,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.admin_action_blog_review(db, review_id, body)
    message = "승인되었습니다." if body.status == "approved" else "반려되었습니다."
    return {"success": True, "data": data, "message": message}
