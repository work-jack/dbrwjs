import math
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import NotFoundException
from app.common.pagination import PaginatedResponse
from app.domains.academy import repository
from app.domains.academy.models import Academy
from app.domains.academy.schemas import (
    AcademyDetail,
    AcademyListItem,
    AcademyMapItem,
    AcademyMapParams,
    AcademyMapResponse,
    AcademySearchParams,
    CategoryResponse,
    CostDetail,
    OperationDetail,
    PopularAcademyItem,
)


def _calc_distance_m(lat1: float, lng1: float, lat2: float, lng2: float) -> int:
    """Calculate approximate distance in meters between two coordinates."""
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng / 2) ** 2
    )
    return int(6371000 * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _to_list_item(
    academy: Academy, ref_lat: float | None = None, ref_lng: float | None = None
) -> AcademyListItem:
    distance_m = None
    if ref_lat is not None and ref_lng is not None:
        distance_m = _calc_distance_m(
            ref_lat, ref_lng, float(academy.latitude), float(academy.longitude)
        )

    age_range = None
    if academy.age_min is not None and academy.age_max is not None:
        age_range = f"{academy.age_min}~{academy.age_max}세"
    elif academy.target_ages:
        age_range = academy.target_ages

    return AcademyListItem(
        id=academy.id,
        name=academy.name,
        categories=[
            CategoryResponse(slug=c.slug, name=c.name, icon_url=c.icon_url)
            for c in academy.categories
        ],
        rating_avg=float(academy.rating_avg),
        review_count=academy.review_count,
        age_range=age_range,
        monthly_cost=academy.monthly_cost_min,
        cost_label=academy.cost_info,
        address=academy.address,
        lat=float(academy.latitude),
        lng=float(academy.longitude),
        distance_m=distance_m,
        phone=academy.phone,
        thumbnail_url=academy.thumbnail_url,
    )


async def _check_saved(db: AsyncSession, user_id: UUID | None, academy_id: UUID) -> bool:
    if user_id is None:
        return False
    from app.domains.user import service as user_service
    return await user_service.is_bookmarked(db, user_id, academy_id)


async def search_academies(
    db: AsyncSession, params: AcademySearchParams
) -> PaginatedResponse[AcademyListItem]:
    academies, total_count = await repository.search_academies(db, params)
    items = [_to_list_item(a, params.lat, params.lng) for a in academies]
    return PaginatedResponse.create(
        items=items,
        total_count=total_count,
        page=params.page,
        size=params.size,
    )


async def get_academy_detail(
    db: AsyncSession, academy_id: UUID, user_id: UUID | None = None
) -> AcademyDetail:
    academy = await repository.get_academy_by_id(db, academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    age_range = None
    if academy.age_min is not None and academy.age_max is not None:
        age_range = f"{academy.age_min}~{academy.age_max}세"
    elif academy.target_ages:
        age_range = academy.target_ages

    return AcademyDetail(
        id=academy.id,
        name=academy.name,
        categories=[
            CategoryResponse(slug=c.slug, name=c.name, icon_url=c.icon_url)
            for c in academy.categories
        ],
        description=academy.description,
        rating_avg=float(academy.rating_avg),
        review_count=academy.review_count,
        age_range=age_range,
        address=academy.address,
        lat=float(academy.latitude),
        lng=float(academy.longitude),
        phone=academy.phone,
        images=[img.image_url for img in academy.images],
        cost=CostDetail(
            monthly_cost=academy.monthly_cost_min,
            label=academy.cost_info,
        ),
        operation=OperationDetail(
            hours=academy.operating_hours,
            target=academy.target_ages,
            capacity=academy.capacity,
        ),
        recent_reviews=[],  # TODO: load from review domain
        is_saved=await _check_saved(db, user_id, academy_id) if user_id else False,
        created_at=academy.created_at,
    )


async def get_popular_academies(
    db: AsyncSession, lat: float, lng: float, limit: int = 10
) -> list[PopularAcademyItem]:
    academies = await repository.get_popular_academies(db, lat, lng, limit)
    return [
        PopularAcademyItem(
            id=a.id,
            name=a.name,
            categories=[
                CategoryResponse(slug=c.slug, name=c.name, icon_url=c.icon_url)
                for c in a.categories
            ],
            rating_avg=float(a.rating_avg),
            review_count=a.review_count,
            distance_m=_calc_distance_m(lat, lng, float(a.latitude), float(a.longitude)),
            thumbnail_url=a.thumbnail_url,
        )
        for a in academies
    ]


async def get_categories(db: AsyncSession) -> list[CategoryResponse]:
    categories = await repository.get_categories(db)
    return [
        CategoryResponse(slug=c.slug, name=c.name, icon_url=c.icon_url) for c in categories
    ]


async def get_map_academies(db: AsyncSession, params: AcademyMapParams) -> AcademyMapResponse:
    academies = await repository.get_map_academies(db, params)
    items = [
        AcademyMapItem(
            id=a.id,
            name=a.name,
            category_slugs=[c.slug for c in a.categories],
            rating_avg=float(a.rating_avg),
            lat=float(a.latitude),
            lng=float(a.longitude),
        )
        for a in academies
    ]
    return AcademyMapResponse(items=items, count=len(items))
