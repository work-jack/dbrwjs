from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.dependencies import get_current_user_required, get_db
from app.domains.review import service
from app.domains.review.schemas import (
    ReviewCreateRequest,
    ReviewReportRequest,
    ReviewUpdateRequest,
)

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/v1", tags=["reviews"])


@router.get("/academies/{academy_id}/reviews")
async def get_academy_reviews(
    academy_id: UUID,
    sort: str = Query(default="latest"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    data = await service.get_reviews_by_academy(db, academy_id, page, size, sort)
    return {"success": True, "data": data, "message": ""}


@router.get("/reviews/recent")
async def get_recent_reviews(
    limit: int = Query(default=3, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    items = await service.get_recent_reviews(db, limit)
    return {"success": True, "data": {"items": items}, "message": ""}


@router.post("/academies/{academy_id}/reviews", status_code=201)
@limiter.limit("5/minute")
async def create_review(
    request: Request,
    academy_id: UUID,
    body: ReviewCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.create_review(db, academy_id, current_user["id"], body)
    return {"success": True, "data": data, "message": "리뷰가 등록되었습니다."}


@router.put("/reviews/{review_id}")
async def update_review(
    review_id: UUID,
    body: ReviewUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.update_review(db, review_id, current_user["id"], body)
    return {"success": True, "data": data, "message": "리뷰가 수정되었습니다."}


@router.delete("/reviews/{review_id}")
async def delete_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.delete_review(db, review_id, current_user["id"])
    return {"success": True, "data": None, "message": "리뷰가 삭제되었습니다."}


@router.post("/reviews/{review_id}/report", status_code=201)
async def report_review(
    review_id: UUID,
    body: ReviewReportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.report_review(db, review_id, current_user["id"], body)
    return {"success": True, "data": None, "message": "신고가 접수되었습니다."}
