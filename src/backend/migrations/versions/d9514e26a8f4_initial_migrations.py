
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'd9514e26a8f4'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('notificationsPatterns',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user', sa.String(length=25), nullable=False),
    sa.Column('event_date', sa.Date(), nullable=False),
    sa.Column('message', sa.String(length=10000), nullable=False),
    sa.Column('transaction_sum', sa.Integer(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('notificationsPatterns')
