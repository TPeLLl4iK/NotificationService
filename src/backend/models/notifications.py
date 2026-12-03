from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, BigInteger, ForeignKey
from sqlalchemy import DateTime, Text, func
from datetime import datetime
from uuid import UUID

from src.database import Base

class NotificationsORM(Base):
    __tablename__ = 'notifications_status'

    id: Mapped[int] = mapped_column(primary_key=True)
    pattern_id: Mapped[int] = mapped_column(ForeignKey('patterns.id', ondelete='RESTRICT'), )
    recipient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('users.id', ondelete='RESTRICT'))
    message: Mapped[str] = mapped_column()
    status: Mapped[str] = mapped_column()
    channel: Mapped[str] = mapped_column()
    # scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False,)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    mailing_id: Mapped[UUID | None] = mapped_column(index=True, nullable=True)
