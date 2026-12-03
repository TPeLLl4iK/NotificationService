"""Group notification results by mailing, preserving existing records."""
from alembic import op
import sqlalchemy as sa

revision = "c39b1a247d02"
down_revision = "4ecdf9a196f1"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("notifications_status", sa.Column("mailing_id", sa.Uuid(), nullable=True))
    op.create_index("ix_notifications_status_mailing_id", "notifications_status", ["mailing_id"])


def downgrade():
    op.drop_index("ix_notifications_status_mailing_id", table_name="notifications_status")
    op.drop_column("notifications_status", "mailing_id")
