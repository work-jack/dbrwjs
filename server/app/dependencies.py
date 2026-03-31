from typing import Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db as _get_db

# Re-export for convenience
get_db = _get_db

_bearer_scheme = HTTPBearer(auto_error=False)
_bearer_scheme_required = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any] | None:
    """Decode JWT and return user info. Returns None if no token provided."""
    if credentials is None:
        return None

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=["HS256"],
        )
        user_id = payload.get("sub")
        if user_id is None:
            return None
        return {"id": UUID(user_id), "role": payload.get("role", "user")}
    except (JWTError, ValueError):
        return None


async def get_current_user_required(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme_required),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """Decode JWT and return user info. Raises 401 if not authenticated."""
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=["HS256"],
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="유효하지 않은 인증 정보입니다.",
            )
        return {"id": UUID(user_id), "role": payload.get("role", "user")}
    except (JWTError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않은 인증 정보입니다.",
        ) from e


async def get_current_admin(
    user: dict[str, Any] = Depends(get_current_user_required),
) -> dict[str, Any]:
    """Ensure the current user has admin role."""
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="관리자 권한이 필요합니다.",
        )
    return user
