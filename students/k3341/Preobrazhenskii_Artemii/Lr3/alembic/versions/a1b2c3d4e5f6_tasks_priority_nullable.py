"""tasks.priority nullable

Revision ID: a1b2c3d4e5f6
Revises: 22173bb634fb
Create Date: 2026-05-09

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "22173bb634fb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("tasks", "priority", existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    op.alter_column("tasks", "priority", existing_type=sa.Integer(), nullable=False)
