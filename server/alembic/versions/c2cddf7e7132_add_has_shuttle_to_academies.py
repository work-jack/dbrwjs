"""add_has_shuttle_to_academies

Revision ID: c2cddf7e7132
Revises: 65a665ebd6fb
Create Date: 2026-04-01 08:21:04.545386

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'c2cddf7e7132'
down_revision: Union[str, None] = '65a665ebd6fb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('academies', sa.Column('has_shuttle', sa.Boolean(), server_default='false', nullable=False))


def downgrade() -> None:
    op.drop_column('academies', 'has_shuttle')
