from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exceptions import ConflictException, NotFoundException
from app.common.pagination import PaginatedResponse
from app.domains.user import repository
from app.domains.user.schemas import (
    BookmarkCategoryResponse,
    BookmarkResponse,
    ChildCreateRequest,
    ChildResponse,
    ChildUpdateRequest,
    UserResponse,
    UserUpdateRequest,
)


def _current_year() -> int:
    return datetime.now(timezone.utc).year


def _child_to_response(child) -> ChildResponse:
    return ChildResponse(
        id=child.id,
        nickname=child.nickname,
        birth_year=child.birth_year,
        age=_current_year() - child.birth_year,
        grade=child.grade,
        created_at=child.created_at,
    )


async def get_my_profile(db: AsyncSession, user_id: UUID) -> UserResponse:
    user = await repository.get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundException("사용자를 찾을 수 없습니다.")

    # Count reviews and bookmarks
    from app.domains.review import repository as review_repo

    review_count = await review_repo.count_reviews_by_user(db, user_id)
    saved_count = await repository.count_bookmarks(db, user_id)

    return UserResponse(
        id=user.id,
        nickname=user.nickname,
        provider=user.oauth_provider,
        review_count=review_count,
        saved_count=saved_count,
        children=[_child_to_response(c) for c in user.children],
        created_at=user.created_at,
    )


async def update_my_profile(
    db: AsyncSession, user_id: UUID, data: UserUpdateRequest
) -> dict:
    user = await repository.get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundException("사용자를 찾을 수 없습니다.")

    # Check nickname uniqueness
    if data.nickname != user.nickname:
        existing = await repository.get_user_by_nickname(db, data.nickname)
        if existing:
            raise ConflictException("이미 사용 중인 닉네임입니다.")

    user = await repository.update_user(db, user, nickname=data.nickname)
    return {"id": user.id, "nickname": user.nickname}


async def get_children(db: AsyncSession, user_id: UUID) -> list[ChildResponse]:
    children = await repository.get_children_by_user(db, user_id)
    return [_child_to_response(c) for c in children]


async def create_child(
    db: AsyncSession, user_id: UUID, data: ChildCreateRequest
) -> ChildResponse:
    count = await repository.count_children(db, user_id)
    if count >= 5:
        raise ConflictException("자녀는 최대 5명까지 등록할 수 있습니다.")

    child = await repository.create_child(
        db,
        user_id=user_id,
        nickname=data.nickname,
        birth_year=data.birth_year,
        grade=data.grade,
    )
    return _child_to_response(child)


async def update_child(
    db: AsyncSession, user_id: UUID, child_id: UUID, data: ChildUpdateRequest
) -> ChildResponse:
    child = await repository.get_child_by_id(db, child_id, user_id)
    if child is None:
        raise NotFoundException("자녀 프로필을 찾을 수 없습니다.")

    child = await repository.update_child(
        db,
        child,
        nickname=data.nickname,
        birth_year=data.birth_year,
        grade=data.grade,
    )
    return _child_to_response(child)


async def delete_child(db: AsyncSession, user_id: UUID, child_id: UUID) -> None:
    child = await repository.get_child_by_id(db, child_id, user_id)
    if child is None:
        raise NotFoundException("자녀 프로필을 찾을 수 없습니다.")
    await repository.delete_child(db, child)


async def get_saved_academies(
    db: AsyncSession, user_id: UUID, page: int, size: int
) -> PaginatedResponse[BookmarkResponse]:
    offset = (page - 1) * size
    bookmarks, total = await repository.get_bookmarks_by_user(db, user_id, offset, size)
    items = []
    for bm in bookmarks:
        academy = bm.academy
        items.append(
            BookmarkResponse(
                id=academy.id,
                name=academy.name,
                categories=[
                    BookmarkCategoryResponse(slug=c.slug, name=c.name)
                    for c in academy.categories
                ],
                rating_avg=float(academy.rating_avg),
                review_count=academy.review_count,
                address=academy.address,
                thumbnail_url=academy.thumbnail_url,
                saved_at=bm.created_at,
            )
        )
    return PaginatedResponse.create(items=items, total_count=total, page=page, size=size)


async def toggle_bookmark(db: AsyncSession, user_id: UUID, academy_id: UUID) -> bool:
    return await repository.toggle_bookmark(db, user_id, academy_id)


async def is_bookmarked(db: AsyncSession, user_id: UUID, academy_id: UUID) -> bool:
    return await repository.is_bookmarked(db, user_id, academy_id)
