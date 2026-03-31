from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.dependencies import get_current_user, get_current_user_required, get_db
from app.domains.academy import service
from app.domains.academy.schemas import (
    AcademyDetail,
    AcademyListItem,
    AcademyMapParams,
    AcademyMapResponse,
    AcademySearchParams,
    CategoryResponse,
    PopularAcademyItem,
    SaveToggleResponse,
)
from app.common.pagination import PaginatedResponse

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/v1", tags=["academies"])


@router.get("/academies")
@limiter.limit("30/minute")
async def search_academies(
    request: Request,
    q: str | None = None,
    category: str | None = None,
    age_min: int | None = None,
    age_max: int | None = None,
    lat: float | None = None,
    lng: float | None = None,
    radius: int = Query(default=3000, le=10000),
    sort: str = Query(default="distance_asc"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    params = AcademySearchParams(
        q=q,
        category=category,
        age_min=age_min,
        age_max=age_max,
        lat=lat,
        lng=lng,
        radius=radius,
        sort=sort,
        page=page,
        size=size,
    )
    result = await service.search_academies(db, params)
    return {"success": True, "data": result, "message": ""}


@router.get("/academies/map")
async def get_map_academies(
    lat: float = Query(...),
    lng: float = Query(...),
    radius: int = Query(default=3000, le=10000),
    category: str | None = None,
    age_min: int | None = None,
    age_max: int | None = None,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    params = AcademyMapParams(
        lat=lat,
        lng=lng,
        radius=radius,
        category=category,
        age_min=age_min,
        age_max=age_max,
    )
    result = await service.get_map_academies(db, params)
    return {"success": True, "data": result, "message": ""}


@router.get("/academies/popular")
async def get_popular_academies(
    lat: float = Query(...),
    lng: float = Query(...),
    limit: int = Query(default=10, le=20),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    items = await service.get_popular_academies(db, lat, lng, limit)
    return {"success": True, "data": {"items": items}, "message": ""}


@router.get("/academies/{academy_id}")
async def get_academy_detail(
    academy_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] | None = Depends(get_current_user),
) -> dict[str, Any]:
    user_id = current_user["id"] if current_user else None
    detail = await service.get_academy_detail(db, academy_id, user_id)
    return {"success": True, "data": detail, "message": ""}


@router.post("/academies/{academy_id}/save")
async def toggle_save_academy(
    academy_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    from app.domains.user import service as user_service

    is_saved = await user_service.toggle_bookmark(db, current_user["id"], academy_id)
    message = "교육기관을 저장했습니다." if is_saved else "저장이 취소되었습니다."
    return {
        "success": True,
        "data": SaveToggleResponse(is_saved=is_saved),
        "message": message,
    }


@router.get("/categories")
async def get_categories(
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    items = await service.get_categories(db)
    return {"success": True, "data": {"items": items}, "message": ""}
