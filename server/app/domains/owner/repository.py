from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.owner.models import OwnerAcademyLink


async def get_claim_by_user_and_academy(
    db: AsyncSession, user_id: UUID, academy_id: UUID
) -> OwnerAcademyLink | None:
    stmt = select(OwnerAcademyLink).where(
        OwnerAcademyLink.user_id == user_id,
        OwnerAcademyLink.academy_id == academy_id,
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_claims_by_user(
    db: AsyncSession, user_id: UUID
) -> list[OwnerAcademyLink]:
    stmt = (
        select(OwnerAcademyLink)
        .where(OwnerAcademyLink.user_id == user_id)
        .order_by(OwnerAcademyLink.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_verified_link(
    db: AsyncSession, user_id: UUID, academy_id: UUID
) -> OwnerAcademyLink | None:
    stmt = select(OwnerAcademyLink).where(
        OwnerAcademyLink.user_id == user_id,
        OwnerAcademyLink.academy_id == academy_id,
        OwnerAcademyLink.verified.is_(True),
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_verified_links_by_user(
    db: AsyncSession, user_id: UUID
) -> list[OwnerAcademyLink]:
    stmt = (
        select(OwnerAcademyLink)
        .where(
            OwnerAcademyLink.user_id == user_id,
            OwnerAcademyLink.verified.is_(True),
        )
        .order_by(OwnerAcademyLink.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_claim(
    db: AsyncSession, link: OwnerAcademyLink
) -> OwnerAcademyLink:
    db.add(link)
    await db.flush()
    return link


async def get_claim_by_id(
    db: AsyncSession, claim_id: UUID
) -> OwnerAcademyLink | None:
    stmt = select(OwnerAcademyLink).where(OwnerAcademyLink.id == claim_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_pending_claims(
    db: AsyncSession, page: int = 1, size: int = 20
) -> tuple[list[OwnerAcademyLink], int]:
    base = select(OwnerAcademyLink).where(
        OwnerAcademyLink.verified.is_(False),
    )

    count_stmt = select(func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = base.order_by(OwnerAcademyLink.created_at.desc()).offset(
        (page - 1) * size
    ).limit(size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    return items, total


async def get_all_claims(
    db: AsyncSession, page: int = 1, size: int = 20
) -> tuple[list[OwnerAcademyLink], int]:
    base = select(OwnerAcademyLink)

    count_stmt = select(func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = base.order_by(OwnerAcademyLink.created_at.desc()).offset(
        (page - 1) * size
    ).limit(size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    return items, total
