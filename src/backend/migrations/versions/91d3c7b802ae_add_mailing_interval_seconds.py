"""Add optional interval to mailing schedules."""

from alembic import op
import sqlalchemy as sa


revision = "91d3c7b802ae"
down_revision = "f2aff1496b84"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "mailing_schedules",
        sa.Column("interval_seconds", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("mailing_schedules", "interval_seconds")
