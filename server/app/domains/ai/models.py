import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AiRecommendation(Base):
    __tablename__ = "ai_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    child_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("children.id", ondelete="CASCADE"), nullable=False
    )
    child_age: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    child_grade: Mapped[str | None] = mapped_column(Text)
    child_gender: Mapped[str | None] = mapped_column(String(10))
    child_personality: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    learning_style: Mapped[str | None] = mapped_column(String(50))
    interests: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    concerns: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    education_priority: Mapped[str | None] = mapped_column(String(50))
    preferred_style: Mapped[str | None] = mapped_column(String(20))
    budget_range: Mapped[str | None] = mapped_column(String(20))
    recommended_categories: Mapped[dict | None] = mapped_column(JSONB)
    advice: Mapped[str | None] = mapped_column(Text)
    response_time_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("idx_ai_recommendations_child", "child_id"),
        Index("idx_ai_recommendations_user", "user_id"),
    )
