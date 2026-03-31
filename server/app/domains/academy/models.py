import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(String(200))
    icon_url: Mapped[str | None] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    academies: Mapped[list["Academy"]] = relationship(
        secondary="academy_categories", back_populates="categories"
    )


class Academy(Base):
    __tablename__ = "academies"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    # Location
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    address_detail: Mapped[str | None] = mapped_column(String(200))
    region_depth1: Mapped[str | None] = mapped_column(String(50))
    region_depth2: Mapped[str | None] = mapped_column(String(50))
    region_depth3: Mapped[str | None] = mapped_column(String(50))
    latitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)
    longitude: Mapped[float] = mapped_column(Numeric(10, 7), nullable=False)

    # Contact
    phone: Mapped[str | None] = mapped_column(String(20))
    website: Mapped[str | None] = mapped_column(String(500))

    # Operation
    operating_hours: Mapped[str | None] = mapped_column(String(200))
    target_ages: Mapped[str | None] = mapped_column(String(100))
    capacity: Mapped[str | None] = mapped_column(String(100))

    # Age filter
    age_min: Mapped[int | None] = mapped_column(SmallInteger)
    age_max: Mapped[int | None] = mapped_column(SmallInteger)

    # Cost
    cost_info: Mapped[str | None] = mapped_column(Text)
    monthly_cost_min: Mapped[int | None] = mapped_column(Integer)
    monthly_cost_max: Mapped[int | None] = mapped_column(Integer)

    # Trial class
    has_trial_class: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    # Shuttle service
    has_shuttle: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    # Image
    thumbnail_url: Mapped[str | None] = mapped_column(Text)

    # Crawling metadata
    crawled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_url: Mapped[str | None] = mapped_column(Text)
    source_hash: Mapped[str | None] = mapped_column(String(64))
    source_names: Mapped[str | None] = mapped_column(String(500))
    trust_score: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")

    # Meta
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="manual")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="active", index=True)
    rating_avg: Mapped[float] = mapped_column(Numeric(2, 1), nullable=False, default=0.0)
    review_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    view_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index(
            "idx_academies_location",
            "latitude",
            "longitude",
            postgresql_where=text("status IN ('active', 'pending')"),
        ),
    )

    # Relationships
    categories: Mapped[list["Category"]] = relationship(
        secondary="academy_categories", back_populates="academies", lazy="selectin"
    )
    images: Mapped[list["AcademyImage"]] = relationship(
        back_populates="academy", lazy="selectin", order_by="AcademyImage.sort_order"
    )


class AcademyCategory(Base):
    __tablename__ = "academy_categories"

    academy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("academies.id", ondelete="CASCADE"), primary_key=True
    )
    category_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class BlogReview(Base):
    __tablename__ = "blog_reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    academy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("academies.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    blog_url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    blog_title: Mapped[str | None] = mapped_column(String(300))
    blog_summary: Mapped[str | None] = mapped_column(Text)
    blog_source: Mapped[str | None] = mapped_column(String(50))  # naver_blog, tistory, other
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    admin_note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    academy: Mapped["Academy"] = relationship(lazy="selectin")


class AcademyImage(Base):
    __tablename__ = "academy_images"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    academy_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("academies.id", ondelete="CASCADE"), nullable=False
    )
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    sort_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    academy: Mapped["Academy"] = relationship(back_populates="images")
