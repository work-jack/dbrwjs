from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.constants import ReviewStatus
from app.domains.review.models import Review, ReviewComment, ReviewImage, ReviewReport


async def _attach_comment_counts(db: AsyncSession, reviews: list[Review]) -> list[Review]:
    """Attach comment_count as a transient attribute to each review."""
    if not reviews:
        return reviews
    review_ids = [r.id for r in reviews]
    stmt = (
        select(ReviewComment.review_id, func.count(ReviewComment.id))
        .where(ReviewComment.review_id.in_(review_ids))
        .group_by(ReviewComment.review_id)
    )
    result = await db.execute(stmt)
    counts = {row[0]: row[1] for row in result.all()}
    for review in reviews:
        review.comment_count = counts.get(review.id, 0)  # type: ignore[attr-defined]
    return reviews


async def get_reviews_by_academy(
    db: AsyncSession,
    academy_id: UUID,
    offset: int,
    limit: int,
    sort: str = "latest",
) -> tuple[list[Review], int]:
    base = select(Review).where(
        Review.academy_id == academy_id,
        Review.status == ReviewStatus.VISIBLE,
    )

    # Count
    count_stmt = select(func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Sorting
    if sort == "rating_desc":
        base = base.order_by(Review.rating.desc(), Review.created_at.desc())
    elif sort == "rating_asc":
        base = base.order_by(Review.rating.asc(), Review.created_at.desc())
    else:  # latest
        base = base.order_by(Review.created_at.desc())

    stmt = base.offset(offset).limit(limit).options(
        selectinload(Review.images),
        selectinload(Review.user),
    )
    result = await db.execute(stmt)
    reviews = list(result.scalars().unique().all())
    await _attach_comment_counts(db, reviews)
    return reviews, total


async def get_recent_reviews(db: AsyncSession, limit: int = 3) -> list[Review]:
    stmt = (
        select(Review)
        .where(Review.status == ReviewStatus.VISIBLE)
        .order_by(Review.created_at.desc())
        .limit(limit)
        .options(
            selectinload(Review.images),
            selectinload(Review.user),
            selectinload(Review.academy),
        )
    )
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())


async def get_review_by_id(db: AsyncSession, review_id: UUID) -> Review | None:
    stmt = (
        select(Review)
        .where(Review.id == review_id)
        .options(
            selectinload(Review.images),
            selectinload(Review.user),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def check_user_reviewed(db: AsyncSession, user_id: UUID, academy_id: UUID) -> bool:
    stmt = select(func.count()).select_from(Review).where(
        Review.user_id == user_id,
        Review.academy_id == academy_id,
        Review.status != ReviewStatus.DELETED,
    )
    result = await db.execute(stmt)
    return (result.scalar() or 0) > 0


async def create_review(
    db: AsyncSession,
    *,
    academy_id: UUID,
    user_id: UUID,
    rating: int,
    content: str,
    child_age: int | None = None,
    child_grade: str | None = None,
) -> Review:
    review = Review(
        academy_id=academy_id,
        user_id=user_id,
        rating=rating,
        content=content,
        child_age=child_age,
        child_grade=child_grade,
    )
    db.add(review)
    await db.flush()
    return review


async def update_review(db: AsyncSession, review: Review, **kwargs) -> Review:
    for key, value in kwargs.items():
        setattr(review, key, value)
    await db.flush()
    return review


async def delete_review(db: AsyncSession, review: Review) -> None:
    review.status = ReviewStatus.DELETED
    await db.flush()


async def create_report(
    db: AsyncSession,
    *,
    review_id: UUID,
    user_id: UUID,
    reason: str,
) -> ReviewReport:
    report = ReviewReport(
        review_id=review_id,
        user_id=user_id,
        reason=reason,
    )
    db.add(report)

    # Increment report_count
    await db.execute(
        update(Review)
        .where(Review.id == review_id)
        .values(report_count=Review.report_count + 1)
    )
    await db.flush()
    return report


async def check_user_reported(db: AsyncSession, user_id: UUID, review_id: UUID) -> bool:
    stmt = select(func.count()).select_from(ReviewReport).where(
        ReviewReport.user_id == user_id,
        ReviewReport.review_id == review_id,
    )
    result = await db.execute(stmt)
    return (result.scalar() or 0) > 0


async def get_reviews_by_user(
    db: AsyncSession,
    user_id: UUID,
    offset: int,
    limit: int,
) -> tuple[list[Review], int]:
    base = select(Review).where(
        Review.user_id == user_id,
        Review.status != ReviewStatus.DELETED,
    )

    count_stmt = select(func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = (
        base.order_by(Review.created_at.desc())
        .offset(offset)
        .limit(limit)
        .options(
            selectinload(Review.images),
            selectinload(Review.academy),
        )
    )
    result = await db.execute(stmt)
    reviews = list(result.scalars().unique().all())
    return reviews, total


async def count_reviews_by_user(db: AsyncSession, user_id: UUID) -> int:
    stmt = select(func.count()).select_from(Review).where(
        Review.user_id == user_id,
        Review.status != ReviewStatus.DELETED,
    )
    result = await db.execute(stmt)
    return result.scalar() or 0


async def anonymize_user_reviews(db: AsyncSession, user_id: UUID) -> None:
    """Set user_id to NULL for all reviews by this user (for account deletion)."""
    await db.execute(
        update(Review).where(Review.user_id == user_id).values(user_id=None)
    )
    await db.flush()


# ── Review Comments ──


async def get_comments_by_review(
    db: AsyncSession, review_id: UUID
) -> list[ReviewComment]:
    stmt = (
        select(ReviewComment)
        .where(ReviewComment.review_id == review_id)
        .order_by(ReviewComment.created_at.asc())
        .options(selectinload(ReviewComment.user))
    )
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())


async def create_comment(
    db: AsyncSession,
    *,
    review_id: UUID,
    user_id: UUID,
    content: str,
) -> ReviewComment:
    comment = ReviewComment(
        review_id=review_id,
        user_id=user_id,
        content=content,
    )
    db.add(comment)
    await db.flush()
    # Reload with user relationship
    stmt = (
        select(ReviewComment)
        .where(ReviewComment.id == comment.id)
        .options(selectinload(ReviewComment.user))
    )
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_comment_by_id(db: AsyncSession, comment_id: UUID) -> ReviewComment | None:
    stmt = (
        select(ReviewComment)
        .where(ReviewComment.id == comment_id)
        .options(selectinload(ReviewComment.user))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def delete_comment(db: AsyncSession, comment: ReviewComment) -> None:
    await db.delete(comment)
    await db.flush()
