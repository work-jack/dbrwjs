from uuid import UUID

from pydantic import BaseModel, Field


class OAuthLoginRequest(BaseModel):
    code: str
    redirect_uri: str


class NaverOAuthLoginRequest(BaseModel):
    code: str
    state: str
    redirect_uri: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = 3600


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = 3600
    user: "LoginUserInfo"


class LoginUserInfo(BaseModel):
    id: UUID
    nickname: str
    provider: str
    is_new: bool = False


class AdminLoginRequest(BaseModel):
    email: str
    password: str


class AdminLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = 3600
    user: "AdminLoginUserInfo"


class AdminLoginUserInfo(BaseModel):
    id: UUID
    email: str
    role: str = "admin"


class AdminPasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)
