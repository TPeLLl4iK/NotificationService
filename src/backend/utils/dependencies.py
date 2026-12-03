from fastapi import Depends, Query
from pydantic import BaseModel
from typing import Annotated
from datetime import date

from src.database import async_session_maker
from src.backend.utils.db_manager import DBManager

async def get_db():
    async with DBManager(session_factory=async_session_maker) as db:
        yield db


DBDep = Annotated[DBManager, Depends(get_db)]

