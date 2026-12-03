from pydantic import BaseModel
from sqlalchemy import select, insert, delete, update
from sqlalchemy.exc import NoResultFound

from src.backend.exceptions import ObjectNotFoundException

class BaseRepository:
    model = None
    schema = None

    def __init__(self, session):
        self.session = session

    async def get_one_or_none(self, **filter_by):
        query = select(self.model).filter_by(**filter_by)
        result = await self.session.execute(query)
        model = result.scalars().one_or_none()
        if model is None:
            return None
        return self.schema.model_validate(model, from_attributes=True)

    async def get_one(self, **filter_by):
        query = select(self.model).filter_by(**filter_by)
        result = await self.session.execute(query)
        try:
            model = result.scalars().one()
        except NoResultFound:
            raise ObjectNotFoundException
        return self.schema.model_validate(model, from_attributes=True)

    async def get_all_with_filter(self, *filter, **filter_by):
        query = select(self.model).filter(*filter).filter_by(**filter_by)
        result = await self.session.execute(query)
        return [self.schema.model_validate(model, from_attributes=True) for model in result.scalars().all()]

    async def create(self, data: BaseModel):
        data_to_add = insert(self.model).values(**data.model_dump()).returning(self.model)
        result = await self.session.execute(data_to_add)
        model = result.scalars().one()
        return self.schema.model_validate(model, from_attributes=True)


    async def delete(self, **filter_by):
        data_to_delete = delete(self.model).filter_by(**filter_by)
        await self.session.execute(data_to_delete)

    async def edit(self, data: BaseModel, exclude_unset: bool = False, **filter_by):
        data_to_update = (
            update(self.model)
            .filter_by(**filter_by)
            .values(**data.model_dump(exclude_unset=exclude_unset))
        )
        await self.session.execute(data_to_update)
