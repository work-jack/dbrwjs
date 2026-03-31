import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import BadRequestException, NotFoundException
from app.domains.admin import repository
from app.domains.admin.schemas import (
    AdminAcademyDetailResponse,
    AdminAcademyListItem,
    AdminAcademyUpdateRequest,
    AdminReviewListItem,
    AdminReviewStatusUpdate,
    BusinessRequestAction,
    BusinessRequestListItem,
    DashboardResponse,
)


# --- Dashboard ---


async def get_dashboard(db: AsyncSession) -> DashboardResponse:
    stats = await repository.get_dashboard_stats(db)
    return DashboardResponse(**stats)


# --- Academy Management ---


async def get_admin_academies(
    db: AsyncSession,
    q: str | None = None,
    status: str | None = None,
    sort: str = "created_desc",
    page: int = 1,
    size: int = 20,
) -> tuple[list[AdminAcademyListItem], int]:
    academies, total = await repository.get_admin_academies(
        db, q=q, status=status, sort=sort, page=page, size=size
    )

    items = []
    for a in academies:
        items.append(
            AdminAcademyListItem(
                id=a.id,
                name=a.name,
                categories=[
                    {"slug": c.slug, "name": c.name} for c in (a.categories or [])
                ],
                status=a.status,
                address=a.address,
                phone=a.phone,
                rating_avg=float(a.rating_avg),
                review_count=a.review_count,
                source=a.source,
                trust_score=a.trust_score,
                created_at=a.created_at,
                updated_at=a.updated_at,
            )
        )

    return items, total


async def get_academy_detail(
    db: AsyncSession, academy_id: uuid.UUID
) -> AdminAcademyDetailResponse:
    academy = await repository.get_academy_by_id(db, academy_id)
    if not academy:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    return AdminAcademyDetailResponse(
        id=academy.id,
        name=academy.name,
        description=academy.description,
        address=academy.address,
        address_detail=academy.address_detail,
        phone=academy.phone,
        website=academy.website,
        operating_hours=academy.operating_hours,
        target_ages=academy.target_ages,
        capacity=academy.capacity,
        age_min=academy.age_min,
        age_max=academy.age_max,
        cost_info=academy.cost_info,
        monthly_cost_min=academy.monthly_cost_min,
        monthly_cost_max=academy.monthly_cost_max,
        latitude=float(academy.latitude),
        longitude=float(academy.longitude),
        status=academy.status,
        source=academy.source,
        trust_score=academy.trust_score,
        rating_avg=float(academy.rating_avg),
        review_count=academy.review_count,
        categories=[
            {"slug": c.slug, "name": c.name} for c in (academy.categories or [])
        ],
        created_at=academy.created_at,
        updated_at=academy.updated_at,
    )


async def update_academy(
    db: AsyncSession,
    academy_id: uuid.UUID,
    body: AdminAcademyUpdateRequest,
) -> dict:
    data = body.model_dump(exclude_none=True)
    # Remove category_slugs from data — handled separately if needed
    data.pop("category_slugs", None)

    academy = await repository.update_academy(db, academy_id, data)
    if not academy:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    return {
        "id": academy.id,
        "name": academy.name,
        "status": academy.status,
        "updated_at": academy.updated_at,
    }


async def delete_academy(db: AsyncSession, academy_id: uuid.UUID) -> None:
    success = await repository.soft_delete_academy(db, academy_id)
    if not success:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")


# --- Review Management ---


async def get_admin_reviews(
    db: AsyncSession,
    status: str | None = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[AdminReviewListItem], int]:
    reviews, total = await repository.get_admin_reviews(
        db, status=status, page=page, size=size
    )

    items = []
    for r in reviews:
        user_data = None
        if r.user:
            user_data = {"id": r.user.id, "nickname": r.user.nickname}
        academy_data = {"id": r.academy.id, "name": r.academy.name}

        items.append(
            AdminReviewListItem(
                id=r.id,
                academy=academy_data,
                user=user_data,
                rating=r.rating,
                content=r.content,
                status=r.status,
                report_count=r.report_count,
                admin_note=r.admin_note,
                created_at=r.created_at,
            )
        )

    return items, total


async def update_review_status(
    db: AsyncSession,
    review_id: uuid.UUID,
    body: AdminReviewStatusUpdate,
) -> dict:
    review = await repository.update_review_status(
        db, review_id, body.status, body.admin_note
    )
    if not review:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")

    return {
        "id": review.id,
        "status": review.status,
        "admin_note": review.admin_note,
    }


# --- Business Request Management ---


async def get_business_requests(
    db: AsyncSession,
    req_type: str | None = None,
    status: str | None = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[BusinessRequestListItem], int]:
    requests, total = await repository.get_business_requests(
        db, req_type=req_type, status=status, page=page, size=size
    )

    items = []
    for req in requests:
        academy_name = None
        if req.academy:
            academy_name = req.academy.name

        items.append(
            BusinessRequestListItem(
                id=req.id,
                request_type=req.request_type,
                status=req.status,
                academy_id=req.academy_id,
                academy_name=academy_name,
                requester_name=req.requester_name,
                requester_phone=req.requester_phone,
                requester_email=req.requester_email,
                admin_note=req.admin_note,
                request_data=req.request_data,
                request_reason=req.request_reason,
                created_at=req.created_at,
            )
        )

    return items, total


async def process_business_request(
    db: AsyncSession,
    request_id: uuid.UUID,
    body: BusinessRequestAction,
    admin_id: uuid.UUID,
) -> dict:
    req = await repository.get_business_request_by_id(db, request_id)
    if not req:
        raise NotFoundException("요청을 찾을 수 없습니다.")

    if req.status != "pending":
        raise BadRequestException("이미 처리된 요청입니다.")

    result = await repository.process_business_request(
        db, request_id, body.status, body.admin_note, admin_id
    )

    message = "승인" if body.status == "approved" else "거부"
    return {
        "id": result.id,
        "status": result.status,
        "admin_note": result.admin_note,
        "processed_at": result.reviewed_at,
    }
