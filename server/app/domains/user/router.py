from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user_required, get_db
from app.domains.user import service
from app.domains.user.schemas import (
    ChildCreateRequest,
    ChildUpdateRequest,
    UserUpdateRequest,
)

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me")
async def get_my_profile(
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.get_my_profile(db, current_user["id"])
    return {"success": True, "data": data, "message": ""}


@router.patch("/me")
async def update_my_profile(
    body: UserUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.update_my_profile(db, current_user["id"], body)
    return {"success": True, "data": data, "message": "닉네임이 변경되었습니다."}


@router.get("/me/children")
async def get_children(
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    items = await service.get_children(db, current_user["id"])
    return {"success": True, "data": {"items": items}, "message": ""}


@router.post("/me/children", status_code=201)
async def create_child(
    body: ChildCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.create_child(db, current_user["id"], body)
    return {"success": True, "data": data, "message": "자녀 프로필이 추가되었습니다."}


@router.put("/me/children/{child_id}")
async def update_child(
    child_id: UUID,
    body: ChildUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.update_child(db, current_user["id"], child_id, body)
    return {"success": True, "data": data, "message": "자녀 프로필이 수정되었습니다."}


@router.delete("/me/children/{child_id}")
async def delete_child(
    child_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.delete_child(db, current_user["id"], child_id)
    return {"success": True, "data": None, "message": "자녀 프로필이 삭제되었습니다."}


@router.get("/me/reviews")
async def get_my_reviews(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    from app.domains.review import service as review_service

    data = await review_service.get_reviews_by_user(db, current_user["id"], page, size)
    return {"success": True, "data": data, "message": ""}


@router.get("/me/saved-academies")
async def get_saved_academies(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.get_saved_academies(db, current_user["id"], page, size)
    return {"success": True, "data": data, "message": ""}
