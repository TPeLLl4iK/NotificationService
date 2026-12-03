from sqlalchemy import select

from src.backend.repositories.base import BaseRepository

from src.backend.models.users import UsersORM
from src.backend.schemas.users import UserAddResponse

from src.backend.exceptions import ObjectNotFoundException

class UsersRepository(BaseRepository):
    model = UsersORM
    schema = UserAddResponse


    async def get_userdata_by_username(self, username):
        query = (
            select(self.model).filter(self.model.username == username)
        )
        result = await self.session.execute(query)
        model = result.scalars().one_or_none()
        if model is None:
            raise ObjectNotFoundException

        return self.schema.model_validate(model, from_attributes=True)
