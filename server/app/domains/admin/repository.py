import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.academy.models import Academy, BlogReview, Category
from app.domains.admin.models import BusinessRequest
from app.domains.review.models import Review
from app.domains.user.models import User


# --- Dashboard ---


async def get_dashboard_stats(db: AsyncSession) -> dict:
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    # Total counts
    total_academies = await db.scalar(
        select(func.count(Academy.id)).where(Academy.status != "deleted")
    )
    total_reviews = await db.scalar(
        select(func.count(Review.id)).where(Review.status != "deleted")
    )
    total_users = await db.scalar(
        select(func.count(User.id)).where(User.is_active.is_(True))
    )
    pending_requests = await db.scalar(
        select(func.count(BusinessRequest.id)).where(
            BusinessRequest.status == "pending"
        )
    )
    reported_reviews = await db.scalar(
        select(func.count(Review.id)).where(Review.status == "reported")
    )

    # Recent stats (7 days)
    new_academies_7d = await db.scalar(
        select(func.count(Academy.id)).where(
            Academy.created_at >= week_ago,
            Academy.status != "deleted",
        )
    )
    new_reviews_7d = await db.scalar(
        select(func.count(Review.id)).where(
            Review.created_at >= week_ago,
            Review.status != "deleted",
        )
    )
    new_users_7d = await db.scalar(
        select(func.count(User.id)).where(
            User.created_at >= week_ago,
            User.is_active.is_(True),
        )
    )

    return {
        "total_academies": total_academies or 0,
        "total_reviews": total_reviews or 0,
        "total_users": total_users or 0,
        "pending_requests": pending_requests or 0,
        "reported_reviews": reported_reviews or 0,
        "recent_stats": {
            "new_academies_7d": new_academies_7d or 0,
            "new_reviews_7d": new_reviews_7d or 0,
            "new_users_7d": new_users_7d or 0,
        },
    }


# --- Academy Management ---


async def get_admin_academies(
    db: AsyncSession,
    q: str | None = None,
    status: str | None = None,
    sort: str = "created_desc",
    page: int = 1,
    size: int = 20,
) -> tuple[list[Academy], int]:
    base = select(Academy).where(Academy.status != "deleted")

    if status:
        base = base.where(Academy.status == status)
    if q:
        base = base.where(Academy.name.ilike(f"%{q}%"))

    # Count
    count_q = select(func.count()).select_from(base.subquery())
    total = await db.scalar(count_q) or 0

    # Sort
    if sort == "created_asc":
        base = base.order_by(Academy.created_at.asc())
    elif sort == "name_asc":
        base = base.order_by(Academy.name.asc())
    elif sort == "review_count_desc":
        base = base.order_by(Academy.review_count.desc())
    else:
        base = base.order_by(Academy.created_at.desc())

    # Pagination
    offset = (page - 1) * size
    base = base.offset(offset).limit(size)

    result = await db.execute(base)
    academies = list(result.scalars().all())

    return academies, total


async def get_academy_by_id(db: AsyncSession, academy_id: uuid.UUID) -> Academy | None:
    result = await db.execute(
        select(Academy).where(Academy.id == academy_id)
    )
    return result.scalar_one_or_none()


async def update_academy(
    db: AsyncSession, academy_id: uuid.UUID, data: dict
) -> Academy | None:
    academy = await get_academy_by_id(db, academy_id)
    if not academy:
        return None

    for key, value in data.items():
        if hasattr(academy, key) and value is not None:
            setattr(academy, key, value)

    await db.flush()
    await db.refresh(academy)
    return academy


async def soft_delete_academy(
    db: AsyncSession, academy_id: uuid.UUID
) -> bool:
    academy = await get_academy_by_id(db, academy_id)
    if not academy:
        return False

    academy.status = "deleted"
    academy.deleted_at = datetime.now(timezone.utc)
    await db.flush()
    return True


# --- Review Management ---


async def get_admin_reviews(
    db: AsyncSession,
    status: str | None = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[Review], int]:
    base = select(Review)

    if status:
        base = base.where(Review.status == status)

    count_q = select(func.count()).select_from(base.subquery())
    total = await db.scalar(count_q) or 0

    base = base.order_by(Review.created_at.desc())
    offset = (page - 1) * size
    base = base.offset(offset).limit(size)

    result = await db.execute(base)
    reviews = list(result.scalars().all())

    return reviews, total


async def update_review_status(
    db: AsyncSession,
    review_id: uuid.UUID,
    new_status: str,
    admin_note: str | None = None,
) -> Review | None:
    result = await db.execute(
        select(Review).where(Review.id == review_id)
    )
    review = result.scalar_one_or_none()
    if not review:
        return None

    # If clearing reported status, set back to visible
    if new_status == "cleared":
        review.status = "visible"
        review.report_count = 0
    else:
        review.status = new_status

    if admin_note is not None:
        review.admin_note = admin_note

    await db.flush()
    await db.refresh(review)
    return review


# --- Business Request Management ---


async def get_business_requests(
    db: AsyncSession,
    req_type: str | None = None,
    status: str | None = None,
    page: int = 1,
    size: int = 20,
) -> tuple[list[BusinessRequest], int]:
    base = select(BusinessRequest)

    if status:
        base = base.where(BusinessRequest.status == status)
    if req_type:
        base = base.where(BusinessRequest.request_type == req_type)

    count_q = select(func.count()).select_from(base.subquery())
    total = await db.scalar(count_q) or 0

    base = base.order_by(BusinessRequest.created_at.desc())
    offset = (page - 1) * size
    base = base.offset(offset).limit(size)

    result = await db.execute(base)
    requests = list(result.scalars().all())

    return requests, total


async def get_business_request_by_id(
    db: AsyncSession, request_id: uuid.UUID
) -> BusinessRequest | None:
    result = await db.execute(
        select(BusinessRequest).where(BusinessRequest.id == request_id)
    )
    return result.scalar_one_or_none()


async def process_business_request(
    db: AsyncSession,
    request_id: uuid.UUID,
    new_status: str,
    admin_note: str | None = None,
    admin_id: uuid.UUID | None = None,
) -> BusinessRequest | None:
    req = await get_business_request_by_id(db, request_id)
    if not req:
        return None

    req.status = new_status
    req.reviewed_at = datetime.now(timezone.utc)
    if admin_note is not None:
        req.admin_note = admin_note
    if admin_id:
        req.reviewed_by = admin_id

    await db.flush()
    await db.refresh(req)
    return req
