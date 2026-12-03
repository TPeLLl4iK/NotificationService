from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String
from datetime import date

from src.database import Base

class PatternsORM(Base):
    __tablename__ = 'patterns'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(25), default=None)
    creation_date: Mapped[date] = mapped_column(default=None)
    message: Mapped[str] = mapped_column(String(10_000))
