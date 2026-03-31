from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.constants import BlogReviewStatus
from app.domains.academy.models import BlogReview


async def get_approved_by_academy(
    db: AsyncSession,
    academy_id: UUID,
) -> list[BlogReview]:
    stmt = (
        select(BlogReview)
        .where(
            BlogReview.academy_id == academy_id,
            BlogReview.status == BlogReviewStatus.APPROVED,
        )
        .order_by(BlogReview.created_at.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_pending_reviews(db: AsyncSession) -> list[BlogReview]:
    stmt = (
        select(BlogReview)
        .where(BlogReview.status == BlogReviewStatus.PENDING)
        .order_by(BlogReview.created_at.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_by_id(db: AsyncSession, review_id: UUID) -> BlogReview | None:
    stmt = select(BlogReview).where(BlogReview.id == review_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_by_url(db: AsyncSession, blog_url: str) -> BlogReview | None:
    stmt = select(BlogReview).where(BlogReview.blog_url == blog_url)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def count_user_monthly(db: AsyncSession, user_id: UUID) -> int:
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    stmt = select(func.count()).select_from(BlogReview).where(
        BlogReview.user_id == user_id,
        BlogReview.created_at >= month_start,
    )
    result = await db.execute(stmt)
    return result.scalar() or 0


async def create_blog_review(
    db: AsyncSession,
    *,
    academy_id: UUID,
    user_id: UUID,
    blog_url: str,
    blog_title: str | None,
    blog_summary: str | None,
    blog_source: str,
) -> BlogReview:
    review = BlogReview(
        academy_id=academy_id,
        user_id=user_id,
        blog_url=blog_url,
        blog_title=blog_title,
        blog_summary=blog_summary,
        blog_source=blog_source,
    )
    db.add(review)
    await db.flush()
    return review


async def update_blog_review(
    db: AsyncSession, review: BlogReview, **kwargs: object
) -> BlogReview:
    for key, value in kwargs.items():
        setattr(review, key, value)
    await db.flush()
    return review
