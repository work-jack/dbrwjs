from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_admin, get_current_user_required, get_db
from app.domains.auth import service
from app.domains.auth.schemas import (
    AdminLoginRequest,
    AdminPasswordChangeRequest,
    NaverOAuthLoginRequest,
    OAuthLoginRequest,
    RefreshTokenRequest,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/kakao")
async def kakao_login(
    body: OAuthLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    data = await service.login_with_kakao(db, body.code, body.redirect_uri)
    return {"success": True, "data": data, "message": ""}


@router.post("/naver")
async def naver_login(
    body: NaverOAuthLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    data = await service.login_with_naver(db, body.code, body.state, body.redirect_uri)
    return {"success": True, "data": data, "message": ""}


@router.post("/refresh")
async def refresh_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    data = await service.refresh_tokens(db, body.refresh_token)
    return {"success": True, "data": data, "message": ""}


@router.post("/logout")
async def logout(
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.logout(db, current_user["id"])
    return {"success": True, "data": None, "message": "로그아웃되었습니다."}


@router.delete("/withdraw")
async def withdraw(
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    await service.withdraw(db, current_user["id"])
    return {"success": True, "data": None, "message": "회원 탈퇴가 완료되었습니다."}


@router.post("/admin/login")
async def admin_login(
    body: AdminLoginRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    data = await service.admin_login(db, body.email, body.password)
    return {"success": True, "data": data, "message": ""}


@router.patch("/admin/password")
async def admin_change_password(
    body: AdminPasswordChangeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_admin),
) -> dict[str, Any]:
    await service.admin_change_password(
        db, current_user["id"], body.current_password, body.new_password
    )
    return {"success": True, "data": None, "message": "비밀번호가 변경되었습니다."}
