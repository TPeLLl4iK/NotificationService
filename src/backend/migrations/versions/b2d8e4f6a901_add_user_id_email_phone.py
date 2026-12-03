"""Add internal user IDs and optional contacts, preserving notification links."""

from alembic import op
import sqlalchemy as sa


revision = "b2d8e4f6a901"
down_revision = "efd8f0b0ffd1"
branch_labels = None
depends_on = None

RECIPIENT_FK = "notifications_status_recipient_id_fkey"


def upgrade() -> None:
    # Prevent concurrent writes while replacing identifiers and their references.
    op.execute("LOCK TABLE users, notifications_status IN ACCESS EXCLUSIVE MODE")
    op.add_column("users", sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False))
    op.add_column("users", sa.Column("email", sa.String(320), nullable=True))
    op.add_column("users", sa.Column("phone", sa.String(32), nullable=True))

    op.drop_constraint(RECIPIENT_FK, "notifications_status", type_="foreignkey")
    op.drop_constraint("users_pkey", "users", type_="primary")
    op.create_primary_key("users_pkey", "users", ["id"])
    op.create_unique_constraint("users_telegram_id_key", "users", ["telegram_id"])

    op.execute("""
        UPDATE notifications_status AS n
        SET recipient_id = u.id
        FROM users AS u
        WHERE n.recipient_id = u.telegram_id
    """)
    op.create_foreign_key(
        RECIPIENT_FK, "notifications_status", "users",
        ["recipient_id"], ["id"], ondelete="RESTRICT",
    )


def downgrade() -> None:
    op.execute("LOCK TABLE users, notifications_status IN ACCESS EXCLUSIVE MODE")
    op.drop_constraint(RECIPIENT_FK, "notifications_status", type_="foreignkey")
    op.execute("""
        UPDATE notifications_status AS n
        SET recipient_id = u.telegram_id
        FROM users AS u
        WHERE n.recipient_id = u.id
    """)
    op.drop_constraint("users_pkey", "users", type_="primary")
    op.drop_constraint("users_telegram_id_key", "users", type_="unique")
    op.create_primary_key("users_pkey", "users", ["telegram_id"])
    op.create_foreign_key(
        RECIPIENT_FK, "notifications_status", "users",
        ["recipient_id"], ["telegram_id"], ondelete="RESTRICT",
    )
    op.drop_column("users", "phone")
    op.drop_column("users", "email")
    op.drop_column("users", "id")
