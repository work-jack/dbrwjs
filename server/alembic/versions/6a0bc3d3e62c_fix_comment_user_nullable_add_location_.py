"""fix_comment_user_nullable_add_location_index

Revision ID: 6a0bc3d3e62c
Revises: 123cbcb4e37a
Create Date: 2026-03-30 16:45:49.731588

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6a0bc3d3e62c'
down_revision: Union[str, None] = '123cbcb4e37a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index('idx_academies_location', 'academies', ['latitude', 'longitude'], unique=False, postgresql_where=sa.text("status IN ('active', 'pending')"))
    op.alter_column('review_comments', 'user_id',
               existing_type=sa.UUID(),
               nullable=True)


def downgrade() -> None:
    op.alter_column('review_comments', 'user_id',
               existing_type=sa.UUID(),
               nullable=False)
    op.drop_index('idx_academies_location', table_name='academies', postgresql_where=sa.text("status IN ('active', 'pending')"))
