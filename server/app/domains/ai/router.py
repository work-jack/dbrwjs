from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.dependencies import get_current_user_required, get_db
from app.domains.ai import service
from app.domains.ai.schemas import SurveyRequest

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


@router.get("/recommendation/{child_id}")
@limiter.limit("10/minute")
async def get_recommendation(
    request: Request,
    child_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.get_recommendation(db, current_user["id"], child_id)
    return {"success": True, "data": data, "message": ""}


@router.post("/recommend")
@limiter.limit("3/minute")
async def submit_survey(
    request: Request,
    body: SurveyRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.submit_survey(db, current_user["id"], body)
    return {"success": True, "data": data, "message": "추천이 완료되었습니다."}
