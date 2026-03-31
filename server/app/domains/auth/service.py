import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.security import (
    create_access_token,
    create_refresh_token,
    create_refresh_token_with_family,
    hash_token,
)
from app.domains.auth import repository as auth_repo
from app.domains.auth.providers import kakao, naver
from app.domains.auth.schemas import (
    AdminLoginResponse,
    AdminLoginUserInfo,
    LoginResponse,
    LoginUserInfo,
    TokenResponse,
)
from app.domains.review import repository as review_repo
from app.domains.user import repository as user_repo

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def login_with_kakao(
    db: AsyncSession, code: str, redirect_uri: str
) -> LoginResponse:
    try:
        access_token = await kakao.exchange_code(code, redirect_uri)
        user_info = await kakao.get_user_info(access_token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="카카오 인증에 실패했습니다.",
        )

    return await _oauth_login_or_register(db, "kakao", user_info)


async def login_with_naver(
    db: AsyncSession, code: str, state: str, redirect_uri: str
) -> LoginResponse:
    try:
        access_token = await naver.exchange_code(code, state, redirect_uri)
        user_info = await naver.get_user_info(access_token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="네이버 인증에 실패했습니다.",
        )

    return await _oauth_login_or_register(db, "naver", user_info)


async def _oauth_login_or_register(
    db: AsyncSession, provider: str, user_info: dict
) -> LoginResponse:
    oauth_id = user_info["id"]
    is_new = False

    user = await user_repo.get_user_by_oauth(db, provider, oauth_id)

    if user is None:
        # Register new user
        # Ensure nickname uniqueness by appending random suffix if needed
        base_nickname = user_info.get("nickname", f"user_{oauth_id[:8]}")
        nickname = base_nickname
        existing = await user_repo.get_user_by_nickname(db, nickname)
        if existing:
            nickname = f"{base_nickname}_{str(uuid.uuid4())[:4]}"

        user = await user_repo.create_user(
            db,
            oauth_provider=provider,
            oauth_id=oauth_id,
            nickname=nickname,
            email=user_info.get("email"),
            profile_image=user_info.get("profile_image"),
        )
        is_new = True
    else:
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="탈퇴한 계정입니다.",
            )
        # Update last login
        await user_repo.update_user(db, user, last_login_at=datetime.now(timezone.utc))

    # Create tokens
    jwt_access = create_access_token(user.id, role="user", provider=provider)
    raw_refresh, token_hash, family_id, expires_at = create_refresh_token(user.id)

    await auth_repo.create_refresh_token(
        db,
        user_id=user.id,
        token_hash=token_hash,
        family_id=family_id,
        expires_at=expires_at,
    )

    return LoginResponse(
        access_token=jwt_access,
        refresh_token=raw_refresh,
        user=LoginUserInfo(
            id=user.id,
            nickname=user.nickname,
            provider=provider,
            is_new=is_new,
        ),
    )


async def refresh_tokens(db: AsyncSession, raw_refresh_token: str) -> TokenResponse:
    token_hash_value = hash_token(raw_refresh_token)
    stored = await auth_repo.get_refresh_token_by_hash(db, token_hash_value)

    if stored is None or stored.is_revoked:
        # If revoked, this might be a token rotation breach — revoke the family
        if stored and stored.is_revoked:
            await auth_repo.revoke_family(db, stored.family_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 리프레시 토큰입니다.",
        )

    if stored.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="만료된 리프레시 토큰입니다.",
        )

    # Revoke the old token
    await auth_repo.revoke_refresh_token(db, stored)

    # Create new tokens (rotation)
    jwt_access = create_access_token(stored.user_id)
    raw_new, new_hash, new_expires = create_refresh_token_with_family(
        stored.user_id, stored.family_id
    )

    await auth_repo.create_refresh_token(
        db,
        user_id=stored.user_id,
        token_hash=new_hash,
        family_id=stored.family_id,
        expires_at=new_expires,
    )

    return TokenResponse(
        access_token=jwt_access,
        refresh_token=raw_new,
    )


async def logout(db: AsyncSession, user_id: uuid.UUID) -> None:
    await auth_repo.revoke_all_user_tokens(db, user_id)


async def withdraw(db: AsyncSession, user_id: uuid.UUID) -> None:
    """Soft-delete user: deactivate, anonymize reviews, revoke tokens."""
    user = await user_repo.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="사용자를 찾을 수 없습니다.",
        )

    # Anonymize reviews (set user_id to NULL)
    await review_repo.anonymize_user_reviews(db, user_id)

    # Revoke all refresh tokens
    await auth_repo.revoke_all_user_tokens(db, user_id)

    # Deactivate user
    await user_repo.deactivate_user(db, user)


async def admin_login(db: AsyncSession, email: str, password: str) -> AdminLoginResponse:
    admin = await auth_repo.get_admin_by_email(db, email)
    if admin is None or not pwd_context.verify(password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 일치하지 않습니다.",
        )

    jwt_access = create_access_token(admin.id, role="admin", provider="email")
    raw_refresh, token_hash, family_id, expires_at = create_refresh_token(admin.id)

    await auth_repo.create_refresh_token(
        db,
        user_id=admin.id,
        token_hash=token_hash,
        family_id=family_id,
        expires_at=expires_at,
    )

    return AdminLoginResponse(
        access_token=jwt_access,
        refresh_token=raw_refresh,
        user=AdminLoginUserInfo(
            id=admin.id,
            email=admin.email,
        ),
    )


async def admin_change_password(
    db: AsyncSession, admin_id: uuid.UUID, current_password: str, new_password: str
) -> None:
    admin = await auth_repo.get_admin_by_id(db, admin_id)
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="관리자를 찾을 수 없습니다.",
        )

    if not pwd_context.verify(current_password, admin.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="현재 비밀번호가 일치하지 않습니다.",
        )

    new_hash = pwd_context.hash(new_password)
    await auth_repo.update_admin_password(db, admin, new_hash)
