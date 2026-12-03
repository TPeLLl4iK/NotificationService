from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base


class MailingScheduleORM(Base):
    __tablename__ = "mailing_schedules"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSON)
    hour: Mapped[int]
    minute: Mapped[int]
    interval_seconds: Mapped[int | None] = mapped_column(nullable=True)
    remaining_runs: Mapped[int]
    is_active: Mapped[bool]
    next_run_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )
