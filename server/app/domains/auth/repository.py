import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.auth.models import AdminUser, RefreshToken


# --- Refresh Tokens ---


async def create_refresh_token(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    token_hash: str,
    family_id: uuid.UUID,
    expires_at: datetime,
) -> RefreshToken:
    token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        family_id=family_id,
        expires_at=expires_at,
    )
    db.add(token)
    await db.flush()
    return token


async def get_refresh_token_by_hash(db: AsyncSession, token_hash: str) -> RefreshToken | None:
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def revoke_refresh_token(db: AsyncSession, token: RefreshToken) -> None:
    token.is_revoked = True
    await db.flush()


async def revoke_family(db: AsyncSession, family_id: uuid.UUID) -> None:
    """Revoke all tokens in a family (token rotation breach detection)."""
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == family_id)
        .values(is_revoked=True)
    )
    await db.flush()


async def revoke_all_user_tokens(db: AsyncSession, user_id: uuid.UUID) -> None:
    """Revoke all refresh tokens for a user (logout/withdraw)."""
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id)
        .values(is_revoked=True)
    )
    await db.flush()


# --- Admin Users ---


async def get_admin_by_email(db: AsyncSession, email: str) -> AdminUser | None:
    stmt = select(AdminUser).where(AdminUser.email == email, AdminUser.is_active.is_(True))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_admin_by_id(db: AsyncSession, admin_id: uuid.UUID) -> AdminUser | None:
    stmt = select(AdminUser).where(AdminUser.id == admin_id, AdminUser.is_active.is_(True))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_admin_password(db: AsyncSession, admin: AdminUser, password_hash: str) -> None:
    admin.password_hash = password_hash
    await db.flush()
