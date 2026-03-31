from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domains.user.models import Bookmark, Child, User


# --- User ---


async def get_user_by_id(db: AsyncSession, user_id: UUID) -> User | None:
    stmt = (
        select(User)
        .where(User.id == user_id, User.is_active.is_(True))
        .options(selectinload(User.children))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_oauth(
    db: AsyncSession, provider: str, oauth_id: str
) -> User | None:
    stmt = select(User).where(
        User.oauth_provider == provider,
        User.oauth_id == oauth_id,
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_nickname(db: AsyncSession, nickname: str) -> User | None:
    stmt = select(User).where(User.nickname == nickname)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    *,
    oauth_provider: str,
    oauth_id: str,
    nickname: str,
    email: str | None = None,
    profile_image: str | None = None,
) -> User:
    user = User(
        oauth_provider=oauth_provider,
        oauth_id=oauth_id,
        nickname=nickname,
        email=email,
        profile_image=profile_image,
    )
    db.add(user)
    await db.flush()
    return user


async def update_user(db: AsyncSession, user: User, **kwargs) -> User:
    for key, value in kwargs.items():
        setattr(user, key, value)
    await db.flush()
    return user


async def deactivate_user(db: AsyncSession, user: User) -> None:
    user.is_active = False
    await db.flush()


# --- Children ---


async def get_children_by_user(db: AsyncSession, user_id: UUID) -> list[Child]:
    stmt = (
        select(Child)
        .where(Child.user_id == user_id)
        .order_by(Child.sort_order.asc(), Child.created_at.asc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_child_by_id(db: AsyncSession, child_id: UUID, user_id: UUID) -> Child | None:
    stmt = select(Child).where(Child.id == child_id, Child.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_child(
    db: AsyncSession,
    *,
    user_id: UUID,
    nickname: str | None,
    birth_year: int,
    grade: str | None,
) -> Child:
    child = Child(
        user_id=user_id,
        nickname=nickname,
        birth_year=birth_year,
        grade=grade,
    )
    db.add(child)
    await db.flush()
    return child


async def update_child(db: AsyncSession, child: Child, **kwargs) -> Child:
    for key, value in kwargs.items():
        setattr(child, key, value)
    await db.flush()
    return child


async def delete_child(db: AsyncSession, child: Child) -> None:
    await db.delete(child)
    await db.flush()


async def count_children(db: AsyncSession, user_id: UUID) -> int:
    stmt = select(func.count()).select_from(Child).where(Child.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar() or 0


# --- Bookmarks ---


async def get_bookmarks_by_user(
    db: AsyncSession, user_id: UUID, offset: int, limit: int
) -> tuple[list[Bookmark], int]:
    base = select(Bookmark).where(Bookmark.user_id == user_id)

    # Count
    count_stmt = select(func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Items
    stmt = (
        base.order_by(Bookmark.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    result = await db.execute(stmt)
    bookmarks = list(result.scalars().all())
    return bookmarks, total


async def toggle_bookmark(
    db: AsyncSession, user_id: UUID, academy_id: UUID
) -> bool:
    """Toggle bookmark. Returns True if bookmarked, False if removed."""
    stmt = select(Bookmark).where(
        Bookmark.user_id == user_id, Bookmark.academy_id == academy_id
    )
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing:
        await db.delete(existing)
        await db.flush()
        return False
    else:
        bookmark = Bookmark(user_id=user_id, academy_id=academy_id)
        db.add(bookmark)
        await db.flush()
        return True


async def is_bookmarked(db: AsyncSession, user_id: UUID, academy_id: UUID) -> bool:
    stmt = select(func.count()).select_from(Bookmark).where(
        Bookmark.user_id == user_id, Bookmark.academy_id == academy_id
    )
    result = await db.execute(stmt)
    return (result.scalar() or 0) > 0


async def count_bookmarks(db: AsyncSession, user_id: UUID) -> int:
    stmt = select(func.count()).select_from(Bookmark).where(Bookmark.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalar() or 0
