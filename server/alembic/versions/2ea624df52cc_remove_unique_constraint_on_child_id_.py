"""remove_unique_constraint_on_child_id_add_index

Revision ID: 2ea624df52cc
Revises: 9c1dab8a9f5d
Create Date: 2026-03-30 17:14:55.211101

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2ea624df52cc'
down_revision: Union[str, None] = '9c1dab8a9f5d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint('uq_recommendation_child', 'ai_recommendations', type_='unique')
    op.create_index('idx_ai_recommendations_child', 'ai_recommendations', ['child_id'], unique=False)


def downgrade() -> None:
    op.drop_index('idx_ai_recommendations_child', table_name='ai_recommendations')
    op.create_unique_constraint('uq_recommendation_child', 'ai_recommendations', ['child_id'])
