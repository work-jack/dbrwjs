"""add_survey_personality_parent_fields

Revision ID: b4f1c2a8d93e
Revises: 2ea624df52cc
Create Date: 2026-03-30 22:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'b4f1c2a8d93e'
down_revision: Union[str, None] = '2ea624df52cc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('ai_recommendations', sa.Column('child_gender', sa.String(10), nullable=True))
    op.add_column('ai_recommendations', sa.Column('child_personality', postgresql.ARRAY(sa.Text()), nullable=True))
    op.add_column('ai_recommendations', sa.Column('learning_style', sa.String(50), nullable=True))
    op.add_column('ai_recommendations', sa.Column('education_priority', sa.String(50), nullable=True))
    op.add_column('ai_recommendations', sa.Column('preferred_style', sa.String(20), nullable=True))
    op.add_column('ai_recommendations', sa.Column('budget_range', sa.String(20), nullable=True))


def downgrade() -> None:
    op.drop_column('ai_recommendations', 'budget_range')
    op.drop_column('ai_recommendations', 'preferred_style')
    op.drop_column('ai_recommendations', 'education_priority')
    op.drop_column('ai_recommendations', 'learning_style')
    op.drop_column('ai_recommendations', 'child_personality')
    op.drop_column('ai_recommendations', 'child_gender')
