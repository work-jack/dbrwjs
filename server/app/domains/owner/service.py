from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.domains.academy.models import Academy
from app.domains.owner import repository
from app.domains.owner.models import OwnerAcademyLink
from app.domains.owner.schemas import (
    AdminOwnerClaimAction,
    AdminOwnerClaimItem,
    OwnerAcademyResponse,
    OwnerAcademyUpdateRequest,
    OwnerClaimRequest,
    OwnerClaimResponse,
    OwnerClaimStatusResponse,
)


async def create_claim(
    db: AsyncSession, user_id: UUID, body: OwnerClaimRequest
) -> OwnerClaimResponse:
    # Check if academy exists
    from app.domains.academy.repository import get_academy_by_id

    academy = await get_academy_by_id(db, body.academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    # Check for existing claim
    existing = await repository.get_claim_by_user_and_academy(
        db, user_id, body.academy_id
    )
    if existing is not None:
        raise ConflictException("이미 인증 요청이 존재합니다.")

    link = OwnerAcademyLink(
        user_id=user_id,
        academy_id=body.academy_id,
        business_registration_url=body.business_registration_url,
        contact_phone=body.contact_phone,
        contact_name=body.contact_name,
    )
    link = await repository.create_claim(db, link)

    return OwnerClaimResponse(
        id=link.id,
        academy_id=link.academy_id,
        academy_name=academy.name,
        verified=link.verified,
        created_at=link.created_at,
    )


async def get_claim_status(
    db: AsyncSession, user_id: UUID
) -> list[OwnerClaimStatusResponse]:
    claims = await repository.get_claims_by_user(db, user_id)
    return [
        OwnerClaimStatusResponse(
            id=c.id,
            academy_id=c.academy_id,
            academy_name=c.academy.name if c.academy else None,
            verified=c.verified,
            admin_note=c.admin_note,
            created_at=c.created_at,
        )
        for c in claims
    ]


async def get_my_academy(
    db: AsyncSession, user_id: UUID
) -> list[OwnerAcademyResponse]:
    links = await repository.get_verified_links_by_user(db, user_id)
    result = []
    for link in links:
        academy = link.academy
        if academy:
            result.append(
                OwnerAcademyResponse(
                    id=academy.id,
                    name=academy.name,
                    description=academy.description,
                    address=academy.address,
                    phone=academy.phone,
                    operating_hours=academy.operating_hours,
                    cost_info=academy.cost_info,
                    monthly_cost_min=academy.monthly_cost_min,
                    monthly_cost_max=academy.monthly_cost_max,
                    has_trial_class=academy.has_trial_class,
                    has_shuttle=academy.has_shuttle,
                    target_ages=academy.target_ages,
                    age_min=academy.age_min,
                    age_max=academy.age_max,
                )
            )
    return result


async def update_my_academy(
    db: AsyncSession, user_id: UUID, academy_id: UUID, body: OwnerAcademyUpdateRequest
) -> OwnerAcademyResponse:
    # Verify ownership
    link = await repository.get_verified_link(db, user_id, academy_id)
    if link is None:
        raise ForbiddenException("인증된 원장만 학원 정보를 수정할 수 있습니다.")

    from sqlalchemy import select

    stmt = select(Academy).where(Academy.id == academy_id)
    result = await db.execute(stmt)
    academy = result.scalar_one_or_none()
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    # Only update provided fields
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(academy, field, value)

    await db.flush()

    return OwnerAcademyResponse(
        id=academy.id,
        name=academy.name,
        description=academy.description,
        address=academy.address,
        phone=academy.phone,
        operating_hours=academy.operating_hours,
        cost_info=academy.cost_info,
        monthly_cost_min=academy.monthly_cost_min,
        monthly_cost_max=academy.monthly_cost_max,
        has_trial_class=academy.has_trial_class,
        has_shuttle=academy.has_shuttle,
        target_ages=academy.target_ages,
        age_min=academy.age_min,
        age_max=academy.age_max,
    )


# Admin functions

async def get_admin_owner_claims(
    db: AsyncSession, page: int = 1, size: int = 20
) -> tuple[list[AdminOwnerClaimItem], int]:
    items, total = await repository.get_all_claims(db, page, size)
    return [
        AdminOwnerClaimItem(
            id=c.id,
            user_id=c.user_id,
            user_nickname=c.user.nickname if c.user else None,
            academy_id=c.academy_id,
            academy_name=c.academy.name if c.academy else None,
            business_registration_url=c.business_registration_url,
            contact_phone=c.contact_phone,
            contact_name=c.contact_name,
            verified=c.verified,
            admin_note=c.admin_note,
            created_at=c.created_at,
        )
        for c in items
    ], total


async def process_owner_claim(
    db: AsyncSession, claim_id: UUID, body: AdminOwnerClaimAction
) -> dict:
    claim = await repository.get_claim_by_id(db, claim_id)
    if claim is None:
        raise NotFoundException("인증 요청을 찾을 수 없습니다.")

    if body.action == "approve":
        claim.verified = True
        claim.verified_at = datetime.now(timezone.utc)
    else:
        # reject: remove the claim or mark with note
        claim.verified = False

    if body.admin_note is not None:
        claim.admin_note = body.admin_note

    await db.flush()

    return {
        "id": str(claim.id),
        "verified": claim.verified,
        "admin_note": claim.admin_note,
    }
