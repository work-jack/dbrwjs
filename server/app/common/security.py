import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.config import settings

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 14


def create_access_token(
    user_id: uuid.UUID,
    role: str = "user",
    provider: str | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    if provider:
        payload["provider"] = provider
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: uuid.UUID) -> tuple[str, str, uuid.UUID, datetime]:
    """Create a refresh token. Returns (raw_token, token_hash, family_id, expires_at)."""
    raw_token = str(uuid.uuid4())
    token_hash = hash_token(raw_token)
    family_id = uuid.uuid4()
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return raw_token, token_hash, family_id, expires_at


def create_refresh_token_with_family(
    user_id: uuid.UUID, family_id: uuid.UUID
) -> tuple[str, str, datetime]:
    """Create a rotated refresh token with existing family. Returns (raw_token, token_hash, expires_at)."""
    raw_token = str(uuid.uuid4())
    token_hash = hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return raw_token, token_hash, expires_at


def decode_token(token: str) -> dict:
    """Decode and validate a JWT token."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])


def hash_token(token: str) -> str:
    """Hash a token for storage."""
    return hashlib.sha256(token.encode()).hexdigest()
