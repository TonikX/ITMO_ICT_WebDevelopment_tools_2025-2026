"""Make categories direction-neutral and reject negative initial balances.

Revision ID: 0002
Revises: 0001
"""
from typing import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint("ck_category_kind", "categories", type_="check")
    op.drop_constraint("uq_category_user_name_kind", "categories", type_="unique")
    op.drop_column("categories", "kind")
    op.create_unique_constraint("uq_category_user_name", "categories", ["user_id", "name"])
    op.create_check_constraint(
        "ck_account_initial_balance_non_negative",
        "accounts",
        "initial_balance >= 0",
    )


def downgrade() -> None:
    op.drop_constraint("ck_account_initial_balance_non_negative", "accounts", type_="check")
    op.drop_constraint("uq_category_user_name", "categories", type_="unique")
    op.add_column("categories", sa.Column("kind", sa.String(10), nullable=True))
    op.execute(
        """
        UPDATE categories
        SET kind = CASE
            WHEN EXISTS (
                SELECT 1 FROM transactions
                WHERE transactions.category_id = categories.id
                  AND transactions.kind = 'income'
            ) THEN 'income'
            ELSE 'expense'
        END
        """
    )
    op.alter_column("categories", "kind", nullable=False)
    op.create_check_constraint("ck_category_kind", "categories", "kind IN ('income', 'expense')")
    op.create_unique_constraint(
        "uq_category_user_name_kind",
        "categories",
        ["user_id", "name", "kind"],
    )
