from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.common.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.domains.review.models import Review
from app.common.pagination import PaginatedResponse
from app.domains.academy import repository as academy_repo
from app.domains.review import repository
from app.domains.user.models import User
from app.domains.review.schemas import (
    AcademyReviewSummary,
    CommentCreateRequest,
    CommentResponse,
    ReviewAcademyBrief,
    ReviewCreateRequest,
    ReviewCreateResponse,
    ReviewReportRequest,
    ReviewResponse,
    ReviewUpdateRequest,
    ReviewUserBrief,
    ReviewWithAcademyResponse,
)


def _review_to_response(review) -> ReviewResponse:
    user_brief = None
    if review.user:
        user_brief = ReviewUserBrief(id=review.user.id, nickname=review.user.nickname)
    return ReviewResponse(
        id=review.id,
        user=user_brief,
        rating=review.rating,
        content=review.content,
        child_age=review.child_age,
        child_grade=review.child_grade,
        photos=[img.image_url for img in review.images],
        comment_count=getattr(review, "comment_count", 0),
        created_at=review.created_at,
        updated_at=review.updated_at,
    )


def _review_to_with_academy(review) -> ReviewWithAcademyResponse:
    user_brief = None
    if review.user:
        user_brief = ReviewUserBrief(id=review.user.id, nickname=review.user.nickname)

    academy = review.academy
    category_slugs = [c.slug for c in academy.categories] if academy.categories else []

    return ReviewWithAcademyResponse(
        id=review.id,
        academy=ReviewAcademyBrief(
            id=academy.id,
            name=academy.name,
            category_slugs=category_slugs,
        ),
        user=user_brief,
        rating=review.rating,
        content=review.content,
        photos=[img.image_url for img in review.images],
        created_at=review.created_at,
    )


async def get_reviews_by_academy(
    db: AsyncSession,
    academy_id: UUID,
    page: int,
    size: int,
    sort: str = "latest",
) -> dict:
    # Verify academy exists
    academy = await academy_repo.get_academy_by_id(db, academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    offset = (page - 1) * size
    reviews, total = await repository.get_reviews_by_academy(db, academy_id, offset, size, sort)

    items = [_review_to_response(r) for r in reviews]
    paginated = PaginatedResponse.create(items=items, total_count=total, page=page, size=size)

    return {
        "academy": AcademyReviewSummary(
            id=academy.id,
            name=academy.name,
            rating_avg=float(academy.rating_avg),
            review_count=academy.review_count,
        ),
        **paginated.model_dump(),
    }


async def get_recent_reviews(db: AsyncSession, limit: int = 3) -> list[ReviewWithAcademyResponse]:
    reviews = await repository.get_recent_reviews(db, limit)
    return [_review_to_with_academy(r) for r in reviews]


async def create_review(
    db: AsyncSession,
    academy_id: UUID,
    user_id: UUID,
    data: ReviewCreateRequest,
) -> ReviewCreateResponse:
    # Verify academy exists
    academy = await academy_repo.get_academy_by_id(db, academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    # Check one review per user per academy
    already_reviewed = await repository.check_user_reviewed(db, user_id, academy_id)
    if already_reviewed:
        raise ConflictException("이미 리뷰를 작성한 교육기관입니다.")

    # Auto-populate child info from user's first child if not provided
    child_age = data.child_age
    child_grade = data.child_grade
    if child_age is None and child_grade is None:
        stmt = select(User).where(User.id == user_id).options(selectinload(User.children))
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        if user and user.children:
            first_child = sorted(user.children, key=lambda c: c.sort_order)[0]
            now_year = datetime.now(timezone.utc).year
            child_age = now_year - first_child.birth_year
            child_grade = first_child.grade

    review = await repository.create_review(
        db,
        academy_id=academy_id,
        user_id=user_id,
        rating=data.rating,
        content=data.content,
        child_age=child_age,
        child_grade=child_grade,
    )

    # Update academy rating cache
    await _update_academy_rating(db, academy_id)

    return ReviewCreateResponse(
        id=review.id,
        academy_id=review.academy_id,
        rating=review.rating,
        content=review.content,
        child_age=review.child_age,
        child_grade=review.child_grade,
        photos=[],
        created_at=review.created_at,
    )


async def _update_academy_rating(db: AsyncSession, academy_id: UUID) -> None:
    """Recalculate and update academy's rating_avg and review_count."""
    from app.domains.academy.models import Academy

    stmt = select(
        func.count(Review.id),
        func.coalesce(func.avg(Review.rating), 0),
    ).where(
        Review.academy_id == academy_id,
        Review.status == "visible",
    )
    result = await db.execute(stmt)
    row = result.one()
    count = row[0]
    avg = float(row[1])

    academy = await db.get(Academy, academy_id)
    if academy:
        academy.review_count = count
        academy.rating_avg = round(avg, 1)
        await db.flush()


async def update_review(
    db: AsyncSession,
    review_id: UUID,
    user_id: UUID,
    data: ReviewUpdateRequest,
) -> dict:
    review = await repository.get_review_by_id(db, review_id)
    if review is None:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")
    if review.user_id != user_id:
        raise ForbiddenException("본인의 리뷰만 수정할 수 있습니다.")

    review = await repository.update_review(
        db,
        review,
        rating=data.rating,
        content=data.content,
        child_age=data.child_age,
        child_grade=data.child_grade,
    )

    # Update academy rating cache
    await _update_academy_rating(db, review.academy_id)

    return {
        "id": review.id,
        "academy_id": review.academy_id,
        "rating": review.rating,
        "content": review.content,
        "photos": [img.image_url for img in review.images],
        "updated_at": review.updated_at,
    }


async def delete_review(
    db: AsyncSession, review_id: UUID, user_id: UUID
) -> None:
    review = await repository.get_review_by_id(db, review_id)
    if review is None:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")
    if review.user_id != user_id:
        raise ForbiddenException("본인의 리뷰만 삭제할 수 있습니다.")
    academy_id = review.academy_id
    await repository.delete_review(db, review)
    await _update_academy_rating(db, academy_id)


async def report_review(
    db: AsyncSession,
    review_id: UUID,
    user_id: UUID,
    data: ReviewReportRequest,
) -> None:
    review = await repository.get_review_by_id(db, review_id)
    if review is None:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")

    already_reported = await repository.check_user_reported(db, user_id, review_id)
    if already_reported:
        raise ConflictException("이미 신고한 리뷰입니다.")

    await repository.create_report(
        db,
        review_id=review_id,
        user_id=user_id,
        reason=data.reason,
    )


async def get_reviews_by_user(
    db: AsyncSession, user_id: UUID, page: int, size: int
) -> PaginatedResponse[ReviewWithAcademyResponse]:
    offset = (page - 1) * size
    reviews, total = await repository.get_reviews_by_user(db, user_id, offset, size)
    items = [_review_to_with_academy(r) for r in reviews]
    return PaginatedResponse.create(items=items, total_count=total, page=page, size=size)


# ── Review Comments ──


def _comment_to_response(comment) -> CommentResponse:
    user_brief = None
    if comment.user:
        user_brief = ReviewUserBrief(id=comment.user.id, nickname=comment.user.nickname)
    return CommentResponse(
        id=comment.id,
        review_id=comment.review_id,
        user=user_brief,
        content=comment.content,
        created_at=comment.created_at,
        updated_at=comment.updated_at,
    )


async def get_comments(db: AsyncSession, review_id: UUID) -> list[CommentResponse]:
    review = await repository.get_review_by_id(db, review_id)
    if review is None:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")
    comments = await repository.get_comments_by_review(db, review_id)
    return [_comment_to_response(c) for c in comments]


async def create_comment(
    db: AsyncSession,
    review_id: UUID,
    user_id: UUID,
    data: CommentCreateRequest,
) -> CommentResponse:
    review = await repository.get_review_by_id(db, review_id)
    if review is None:
        raise NotFoundException("리뷰를 찾을 수 없습니다.")

    comment = await repository.create_comment(
        db,
        review_id=review_id,
        user_id=user_id,
        content=data.content,
    )
    return _comment_to_response(comment)


async def delete_comment(
    db: AsyncSession, comment_id: UUID, user_id: UUID
) -> None:
    comment = await repository.get_comment_by_id(db, comment_id)
    if comment is None:
        raise NotFoundException("댓글을 찾을 수 없습니다.")
    if comment.user_id != user_id:
        raise ForbiddenException("본인의 댓글만 삭제할 수 있습니다.")
    await repository.delete_comment(db, comment)
