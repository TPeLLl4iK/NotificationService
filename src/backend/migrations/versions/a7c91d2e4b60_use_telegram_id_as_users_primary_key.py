"""Rename logs to users and use telegram_id as the primary key."""

from alembic import op
import sqlalchemy as sa


revision = "a7c91d2e4b60"
down_revision = "f6edc87b96af"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.rename_table("logs", "users")
    op.drop_constraint("logs_pkey", "users", type_="primary")
    op.create_primary_key("users_pkey", "users", ["telegram_id"])
    op.alter_column("users", "username", existing_type=sa.String(), nullable=True)


def downgrade() -> None:
    # The old schema requires unique, non-null usernames. If newer data
    # violates that requirement, PostgreSQL rejects the transactional rollback.
    op.alter_column("users", "username", existing_type=sa.String(), nullable=False)
    op.drop_constraint("users_pkey", "users", type_="primary")
    op.create_primary_key("logs_pkey", "users", ["username"])
    op.rename_table("users", "logs")
