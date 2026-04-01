from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator
import re


class OwnerClaimRequest(BaseModel):
    academy_id: UUID
    business_registration_url: str = Field(..., min_length=1, max_length=2000)

    @field_validator('business_registration_url')
    @classmethod
    def validate_url(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r'^https?://', v):
            raise ValueError('URL은 http:// 또는 https://로 시작해야 합니다')
        # 위험한 프로토콜 차단
        if re.match(r'^(javascript|data|vbscript):', v, re.IGNORECASE):
            raise ValueError('허용되지 않는 URL 형식입니다')
        return v
    contact_phone: str = Field(..., min_length=1, max_length=20)
    contact_name: str = Field(..., min_length=1, max_length=50)


class OwnerClaimResponse(BaseModel):
    id: UUID
    academy_id: UUID
    academy_name: str | None = None
    verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class OwnerClaimStatusResponse(BaseModel):
    id: UUID
    academy_id: UUID
    academy_name: str | None = None
    verified: bool
    admin_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class OwnerAcademyUpdateRequest(BaseModel):
    description: str | None = None
    operating_hours: str | None = None
    cost_info: str | None = None
    monthly_cost_min: int | None = None
    monthly_cost_max: int | None = None
    has_trial_class: bool | None = None
    has_shuttle: bool | None = None
    target_ages: str | None = None
    age_min: int | None = None
    age_max: int | None = None


class OwnerAcademyResponse(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    address: str
    phone: str | None = None
    operating_hours: str | None = None
    cost_info: str | None = None
    monthly_cost_min: int | None = None
    monthly_cost_max: int | None = None
    has_trial_class: bool = False
    has_shuttle: bool = False
    target_ages: str | None = None
    age_min: int | None = None
    age_max: int | None = None

    model_config = {"from_attributes": True}


# Admin schemas

class AdminOwnerClaimItem(BaseModel):
    id: UUID
    user_id: UUID
    user_nickname: str | None = None
    academy_id: UUID
    academy_name: str | None = None
    business_registration_url: str | None = None
    contact_phone: str | None = None
    contact_name: str | None = None
    verified: bool
    admin_note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminOwnerClaimAction(BaseModel):
    action: str = Field(..., pattern="^(approve|reject)$")
    admin_note: str | None = None
