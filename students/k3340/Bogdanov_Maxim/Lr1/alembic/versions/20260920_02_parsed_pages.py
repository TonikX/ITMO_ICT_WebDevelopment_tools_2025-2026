"""add parsed pages table

Revision ID: 20260920_02
Revises: 20260920_01
Create Date: 2026-09-20 22:10:00
"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260920_02"
down_revision: str | None = "20260920_01"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "parsed_pages",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("approach", sa.String(length=32), nullable=False),
        sa.Column("host", sa.String(length=255), nullable=True),
        sa.Column("parsed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("url", "approach", name="uq_parsed_pages_url_approach"),
    )
    op.create_index(op.f("ix_parsed_pages_owner_id"), "parsed_pages", ["owner_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_parsed_pages_owner_id"), table_name="parsed_pages")
    op.drop_table("parsed_pages")
