"""Initial banking schema."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "70c7c7f8641c"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("balance", sa.Numeric(12, 2), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_customers_id",
        "customers",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_customers_id", table_name="customers")
    op.drop_table("customers")
