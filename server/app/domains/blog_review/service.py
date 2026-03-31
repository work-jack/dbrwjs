from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import BadRequestException, ConflictException, NotFoundException
from app.domains.academy import repository as academy_repo
from app.domains.blog_review import repository
from app.domains.blog_review.blog_parser import fetch_blog_meta
from app.domains.blog_review.schemas import (
    BlogReviewAdminAction,
    BlogReviewAdminListItem,
    BlogReviewCreateRequest,
    BlogReviewResponse,
)

MAX_MONTHLY_SUBMISSIONS = 2


async def get_approved_blog_reviews(
    db: AsyncSession, academy_id: UUID
) -> list[BlogReviewResponse]:
    academy = await academy_repo.get_academy_by_id(db, academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    reviews = await repository.get_approved_by_academy(db, academy_id)
    return [BlogReviewResponse.model_validate(r) for r in reviews]


async def submit_blog_review(
    db: AsyncSession,
    academy_id: UUID,
    user_id: UUID,
    data: BlogReviewCreateRequest,
) -> BlogReviewResponse:
    # Verify academy exists
    academy = await academy_repo.get_academy_by_id(db, academy_id)
    if academy is None:
        raise NotFoundException("교육기관을 찾을 수 없습니다.")

    # Check duplicate URL
    existing = await repository.get_by_url(db, data.blog_url)
    if existing is not None:
        raise ConflictException("이미 등록된 블로그 URL입니다.")

    # Check monthly limit
    monthly_count = await repository.count_user_monthly(db, user_id)
    if monthly_count >= MAX_MONTHLY_SUBMISSIONS:
        raise BadRequestException(
            f"월 {MAX_MONTHLY_SUBMISSIONS}회까지 등록 가능합니다. 다음 달에 다시 시도해주세요."
        )

    # Fetch blog metadata
    meta = await fetch_blog_meta(data.blog_url)

    review = await repository.create_blog_review(
        db,
        academy_id=academy_id,
        user_id=user_id,
        blog_url=data.blog_url,
        blog_title=meta.title,
        blog_summary=meta.summary,
        blog_source=meta.source,
    )

    return BlogReviewResponse.model_validate(review)


async def get_pending_blog_reviews(
    db: AsyncSession,
) -> list[BlogReviewAdminListItem]:
    reviews = await repository.get_pending_reviews(db)
    items = []
    for r in reviews:
        items.append(
            BlogReviewAdminListItem(
                id=r.id,
                academy_id=r.academy_id,
                academy_name=r.academy.name if r.academy else "",
                blog_url=r.blog_url,
                blog_title=r.blog_title,
                blog_summary=r.blog_summary,
                blog_source=r.blog_source,
                status=r.status,
                admin_note=r.admin_note,
                created_at=r.created_at,
            )
        )
    return items


async def admin_action_blog_review(
    db: AsyncSession,
    review_id: UUID,
    action: BlogReviewAdminAction,
) -> BlogReviewResponse:
    review = await repository.get_by_id(db, review_id)
    if review is None:
        raise NotFoundException("블로그 후기를 찾을 수 없습니다.")

    updates: dict[str, object] = {"status": action.status}
    if action.admin_note is not None:
        updates["admin_note"] = action.admin_note
    if action.blog_title is not None:
        updates["blog_title"] = action.blog_title
    if action.blog_summary is not None:
        updates["blog_summary"] = action.blog_summary

    review = await repository.update_blog_review(db, review, **updates)

    # TODO: Send notification to user (email/push) when blog review is approved/rejected

    return BlogReviewResponse.model_validate(review)
