import asyncio
import math
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.pagination import PaginationParams
from app.dependencies import get_current_admin, get_db
from app.domains.admin import service
from app.domains.admin.schemas import (
    AdminAcademyUpdateRequest,
    AdminReviewStatusUpdate,
    BusinessRequestAction,
)

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


# --- Dashboard ---


@router.get("/dashboard")
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.get_dashboard(db)
    return {"success": True, "data": data.model_dump(), "message": ""}


# --- Academy Management ---


@router.get("/academies")
async def get_admin_academies(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    sort: str = Query(default="created_desc"),
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items, total = await service.get_admin_academies(
        db,
        q=q,
        status=status,
        sort=sort,
        page=pagination.page,
        size=pagination.size,
    )
    return {
        "success": True,
        "data": {
            "items": [item.model_dump() for item in items],
            "pagination": {
                "page": pagination.page,
                "size": pagination.size,
                "total_count": total,
                "total_pages": math.ceil(total / pagination.size) if pagination.size > 0 else 0,
            },
        },
        "message": "",
    }


@router.get("/academies/{academy_id}")
async def get_academy_detail(
    academy_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.get_academy_detail(db, academy_id)
    return {"success": True, "data": data.model_dump(), "message": ""}


@router.put("/academies/{academy_id}")
async def update_academy(
    academy_id: UUID,
    body: AdminAcademyUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.update_academy(db, academy_id, body)
    return {
        "success": True,
        "data": data,
        "message": "교육기관 정보가 수정되었습니다.",
    }


@router.delete("/academies/{academy_id}")
async def delete_academy(
    academy_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    await service.delete_academy(db, academy_id)
    return {
        "success": True,
        "data": None,
        "message": "교육기관이 삭제되었습니다.",
    }


# --- Review Management ---


@router.get("/reviews")
async def get_admin_reviews(
    status: str | None = Query(default=None),
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items, total = await service.get_admin_reviews(
        db, status=status, page=pagination.page, size=pagination.size
    )
    return {
        "success": True,
        "data": {
            "items": [item.model_dump() for item in items],
            "pagination": {
                "page": pagination.page,
                "size": pagination.size,
                "total_count": total,
                "total_pages": math.ceil(total / pagination.size) if pagination.size > 0 else 0,
            },
        },
        "message": "",
    }


@router.patch("/reviews/{review_id}")
async def update_review_status(
    review_id: UUID,
    body: AdminReviewStatusUpdate,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.update_review_status(db, review_id, body)
    return {
        "success": True,
        "data": data,
        "message": "리뷰 상태가 변경되었습니다.",
    }


# --- Business Request Management ---


@router.get("/requests")
async def get_business_requests(
    type: str | None = Query(default=None),
    status: str | None = Query(default=None),
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items, total = await service.get_business_requests(
        db,
        req_type=type,
        status=status,
        page=pagination.page,
        size=pagination.size,
    )
    return {
        "success": True,
        "data": {
            "items": [item.model_dump() for item in items],
            "pagination": {
                "page": pagination.page,
                "size": pagination.size,
                "total_count": total,
                "total_pages": math.ceil(total / pagination.size) if pagination.size > 0 else 0,
            },
        },
        "message": "",
    }


@router.get("/requests/{request_id}")
async def get_business_request_detail(
    request_id: UUID,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items, _ = await service.get_business_requests(db, page=1, size=1)
    # Use repository directly for single item
    from app.domains.admin.repository import get_business_request_by_id
    from app.common.exceptions import NotFoundException

    req = await get_business_request_by_id(db, request_id)
    if not req:
        raise NotFoundException("요청을 찾을 수 없습니다.")

    academy_name = req.academy.name if req.academy else None
    data = {
        "id": req.id,
        "request_type": req.request_type,
        "status": req.status,
        "academy_id": req.academy_id,
        "academy_name": academy_name,
        "requester_name": req.requester_name,
        "requester_phone": req.requester_phone,
        "requester_email": req.requester_email,
        "admin_note": req.admin_note,
        "request_data": req.request_data,
        "request_reason": req.request_reason,
        "created_at": req.created_at,
    }
    return {"success": True, "data": data, "message": ""}


@router.patch("/requests/{request_id}")
async def process_business_request(
    request_id: UUID,
    body: BusinessRequestAction,
    db: AsyncSession = Depends(get_db),
    admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.process_business_request(
        db, request_id, body, admin["id"]
    )
    message = "승인되었습니다." if body.status == "approved" else "거부되었습니다."
    return {"success": True, "data": data, "message": message}


# --- Scheduler Management ---


@router.get("/scheduler/status")
async def get_scheduler_status(
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    from app.scheduler import get_scheduler_status

    status = get_scheduler_status()
    return {"success": True, "data": status, "message": ""}


@router.post("/scheduler/trigger")
async def trigger_crawl_job(
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    from app.scheduler import weekly_crawl_job

    asyncio.create_task(weekly_crawl_job())
    return {
        "success": True,
        "data": None,
        "message": "주간 크롤링이 백그라운드에서 시작되었습니다.",
    }
