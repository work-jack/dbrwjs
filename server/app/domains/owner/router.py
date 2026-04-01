import math
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_current_user_required, get_db
from app.domains.owner import service
from app.domains.owner.schemas import (
    AdminOwnerClaimAction,
    OwnerAcademyUpdateRequest,
    OwnerClaimRequest,
)

router = APIRouter(prefix="/api/v1", tags=["owner"])


# --- Owner Endpoints ---


@router.post("/owner/claim")
async def create_owner_claim(
    body: OwnerClaimRequest,
    db: AsyncSession = Depends(get_db),
    user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.create_claim(db, user["id"], body)
    return {
        "success": True,
        "data": data.model_dump(mode="json"),
        "message": "원장 인증 요청이 접수되었습니다.",
    }


@router.get("/owner/claim/status")
async def get_claim_status(
    db: AsyncSession = Depends(get_db),
    user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.get_claim_status(db, user["id"])
    return {
        "success": True,
        "data": [item.model_dump(mode="json") for item in data],
        "message": "",
    }


@router.get("/owner/academy")
async def get_my_academy(
    db: AsyncSession = Depends(get_db),
    user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.get_my_academy(db, user["id"])
    return {
        "success": True,
        "data": [item.model_dump(mode="json") for item in data],
        "message": "",
    }


@router.put("/owner/academy")
async def update_my_academy(
    body: OwnerAcademyUpdateRequest,
    academy_id: UUID = Query(...),
    db: AsyncSession = Depends(get_db),
    user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.update_my_academy(db, user["id"], academy_id, body)
    return {
        "success": True,
        "data": data.model_dump(mode="json"),
        "message": "학원 정보가 수정되었습니다.",
    }


# --- Admin Endpoints ---


@router.get("/admin/owner-claims")
async def get_admin_owner_claims(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    items, total = await service.get_admin_owner_claims(db, page, size)
    return {
        "success": True,
        "data": {
            "items": [item.model_dump(mode="json") for item in items],
            "pagination": {
                "page": page,
                "size": size,
                "total_count": total,
                "total_pages": math.ceil(total / size) if size > 0 else 0,
            },
        },
        "message": "",
    }


@router.patch("/admin/owner-claims/{claim_id}")
async def process_owner_claim(
    claim_id: UUID,
    body: AdminOwnerClaimAction,
    db: AsyncSession = Depends(get_db),
    _admin: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    data = await service.process_owner_claim(db, claim_id, body)
    message = "승인되었습니다." if body.action == "approve" else "거부되었습니다."
    return {"success": True, "data": data, "message": message}
