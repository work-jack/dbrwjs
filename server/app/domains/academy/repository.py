import math
from uuid import UUID

from sqlalchemy import Float, case, cast, func, literal_column, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.constants import AcademyStatus
from app.domains.academy.models import Academy, AcademyCategory, Category
from app.domains.academy.schemas import AcademyMapParams, AcademySearchParams

# Approximate conversion: 1 degree latitude ~ 111320 meters
_DEG_TO_M = 111320.0


def _haversine_distance_expr(lat: float, lng: float) -> Float:
    """SQL expression for approximate distance in meters using Haversine formula."""
    lat_rad = func.radians(cast(Academy.latitude, Float))
    lng_rad = func.radians(cast(Academy.longitude, Float))
    ref_lat_rad = func.radians(literal_column(str(lat)))
    ref_lng_rad = func.radians(literal_column(str(lng)))

    dlat = lat_rad - ref_lat_rad
    dlng = lng_rad - ref_lng_rad

    a = func.power(func.sin(dlat / 2), 2) + func.cos(ref_lat_rad) * func.cos(lat_rad) * func.power(func.sin(dlng / 2), 2)
    c = 2 * func.atan2(func.sqrt(a), func.sqrt(1 - a))
    return cast(6371000 * c, Float)


def _apply_bounding_box(stmt, lat: float, lng: float, radius: int):
    """Apply bounding box filter for efficient location queries."""
    lat_delta = radius / _DEG_TO_M
    lng_delta = radius / (_DEG_TO_M * math.cos(math.radians(lat)))
    stmt = stmt.where(
        Academy.latitude.between(lat - lat_delta, lat + lat_delta),
        Academy.longitude.between(lng - lng_delta, lng + lng_delta),
    )
    return stmt


def _apply_common_filters(stmt, category: str | None, age_min: int | None, age_max: int | None):
    """Apply category and age filters. Supports comma-separated category slugs."""
    if category:
        slugs = [s.strip() for s in category.split(",") if s.strip()]
        if len(slugs) == 1:
            stmt = stmt.where(
                Academy.id.in_(
                    select(AcademyCategory.academy_id)
                    .join(Category, Category.id == AcademyCategory.category_id)
                    .where(Category.slug == slugs[0])
                )
            )
        elif slugs:
            stmt = stmt.where(
                Academy.id.in_(
                    select(AcademyCategory.academy_id)
                    .join(Category, Category.id == AcademyCategory.category_id)
                    .where(Category.slug.in_(slugs))
                )
            )
    if age_min is not None:
        stmt = stmt.where(
            (Academy.age_max.is_(None)) | (Academy.age_max >= age_min)
        )
    if age_max is not None:
        stmt = stmt.where(
            (Academy.age_min.is_(None)) | (Academy.age_min <= age_max)
        )
    return stmt


async def search_academies(
    db: AsyncSession,
    params: AcademySearchParams,
) -> tuple[list[Academy], int]:
    """Search academies with filters, sorting, and pagination. Returns (items, total_count)."""
    base = select(Academy).where(Academy.status.in_([AcademyStatus.ACTIVE, AcademyStatus.PENDING]))

    # Keyword search
    if params.q:
        base = base.where(Academy.name.ilike(f"%{params.q}%"))

    # Common filters
    base = _apply_common_filters(base, params.category, params.age_min, params.age_max)

    # Location bounding box
    if params.lat is not None and params.lng is not None:
        base = _apply_bounding_box(base, params.lat, params.lng, params.radius)

    # Count total
    count_stmt = select(func.count()).select_from(base.subquery())
    total_count = (await db.execute(count_stmt)).scalar() or 0

    # Sorting
    if params.sort == "rating_desc":
        base = base.order_by(Academy.rating_avg.desc(), Academy.review_count.desc())
    elif params.sort == "cost_asc":
        base = base.order_by(
            case((Academy.monthly_cost_min.is_(None), 1), else_=0),
            Academy.monthly_cost_min.asc(),
        )
    elif params.sort == "review_count_desc":
        base = base.order_by(Academy.review_count.desc(), Academy.rating_avg.desc())
    elif params.lat is not None and params.lng is not None:
        # distance_asc (default when location is available)
        distance = _haversine_distance_expr(params.lat, params.lng)
        base = base.order_by(distance.asc())
    else:
        base = base.order_by(Academy.created_at.desc())

    # Pagination
    base = base.offset(params.offset).limit(params.size)
    base = base.options(selectinload(Academy.categories), selectinload(Academy.images))

    result = await db.execute(base)
    academies = list(result.scalars().unique().all())
    return academies, total_count


async def get_academy_by_id(db: AsyncSession, academy_id: UUID) -> Academy | None:
    """Get a single academy by ID with all relationships loaded."""
    stmt = (
        select(Academy)
        .where(Academy.id == academy_id, Academy.status != AcademyStatus.DELETED)
        .options(selectinload(Academy.categories), selectinload(Academy.images))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_popular_academies(
    db: AsyncSession, lat: float, lng: float, limit: int = 10
) -> list[Academy]:
    """Get popular academies near a location, sorted by rating.
    Falls back to nationwide if no nearby results."""
    stmt = select(Academy).where(Academy.status.in_([AcademyStatus.ACTIVE, AcademyStatus.PENDING]))
    stmt = _apply_bounding_box(stmt, lat, lng, radius=10000)
    stmt = (
        stmt.order_by(Academy.rating_avg.desc(), Academy.review_count.desc())
        .limit(limit)
        .options(selectinload(Academy.categories))
    )
    result = await db.execute(stmt)
    academies = list(result.scalars().unique().all())

    # 주변에 결과가 없으면 전국에서 인기순으로 가져오기
    if not academies:
        stmt_fallback = (
            select(Academy)
            .where(Academy.status.in_([AcademyStatus.ACTIVE, AcademyStatus.PENDING]))
            .order_by(Academy.rating_avg.desc(), Academy.review_count.desc())
            .limit(limit)
            .options(selectinload(Academy.categories))
        )
        result_fallback = await db.execute(stmt_fallback)
        academies = list(result_fallback.scalars().unique().all())

    return academies


async def get_categories(db: AsyncSession) -> list[Category]:
    """Get all active categories sorted by sort_order."""
    stmt = (
        select(Category)
        .where(Category.is_active.is_(True))
        .order_by(Category.sort_order.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_map_academies(
    db: AsyncSession, params: AcademyMapParams
) -> list[Academy]:
    """Get lightweight academy data for map pins within a radius."""
    stmt = select(Academy).where(Academy.status.in_([AcademyStatus.ACTIVE, AcademyStatus.PENDING]))
    stmt = _apply_bounding_box(stmt, params.lat, params.lng, params.radius)
    stmt = _apply_common_filters(stmt, params.category, params.age_min, params.age_max)
    stmt = stmt.limit(200).options(selectinload(Academy.categories))

    result = await db.execute(stmt)
    return list(result.scalars().unique().all())
