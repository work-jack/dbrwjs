from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user_required, get_db
from app.domains.review import service
from app.domains.review.schemas import CommentCreateRequest

router = APIRouter(prefix="/api/v1", tags=["review-comments"])


@router.get("/reviews/{review_id}/comments")
async def get_review_comments(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    items = await service.get_comments(db, review_id)
    return {"success": True, "data": {"items": items}, "message": ""}


@router.post("/reviews/{review_id}/comments", status_code=201)
async def create_review_comment(
    review_id: UUID,
    body: CommentCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    data = await service.create_comment(db, review_id, current_user["id"], body)
    return {"success": True, "data": data, "message": "댓글이 등록되었습니다."}


@router.delete("/comments/{comment_id}")
async def delete_comment(
    comment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.delete_comment(db, comment_id, current_user["id"])
    return {"success": True, "data": None, "message": "댓글이 삭제되었습니다."}
