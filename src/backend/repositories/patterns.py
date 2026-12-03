from sqlalchemy import select, func
from sqlalchemy.exc import NoResultFound

from datetime import date

from src.backend.schemas.patterns import PatternsAddResponse
from src.backend.models.patterns import PatternsORM
from src.backend.repositories.base import BaseRepository
from src.backend.exceptions import ObjectNotFoundException

class PatternsRepository(BaseRepository):
    model = PatternsORM
    schema = PatternsAddResponse

    async def get_filtered_patterns(self, name: str, creation_date: date, keywords: str):

        query = select(self.model)
        if name: 
            query = query.filter(func.lower(PatternsORM.name).contains(name.strip().lower()))
        if keywords: 
            query = query.filter(func.lower(PatternsORM.message).contains(keywords.strip().lower()))
        if creation_date: 
            query = query.filter(PatternsORM.creation_date == creation_date)

        result = await self.session.execute(query)
        try:
            patterns_list = [self.schema.model_validate(model, from_attributes=True) for model in result.scalars().all()]

        except NoResultFound:
            raise ObjectNotFoundException

        return patterns_list