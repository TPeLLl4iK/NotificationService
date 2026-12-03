from sqlalchemy import Date, String, BigInteger, Identity
from sqlalchemy.orm import Mapped, mapped_column
from datetime import date

from src.database import Base



class UsersORM(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    telegram_id: Mapped[int | None] = mapped_column(BigInteger, unique=True)
    username: Mapped[str | None] = mapped_column(String, nullable=True)
    first_name: Mapped[str] = mapped_column(String)
    sent_time: Mapped[date] = mapped_column(Date)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    
