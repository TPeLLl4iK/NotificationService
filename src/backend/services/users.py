import logging


from redis.exceptions import RedisError

from src.backend.init import redis_manager
from src.backend.schemas.users import UserAddRequest, UserPatchRequest
from src.backend.services.base import BaseService
from src.backend.exceptions import ObjectNotFoundException, UserNotFoundException

class UsersService(BaseService):
    async def get_one_user(self, user_id: int):
        key = f'user:{user_id}'

        try:
            cached = await redis_manager.get(key)

        except RedisError:
            logging.exception("Redis недоступен, читаем шаблон из БД")
            cached = None

        if cached is not None:
            return UserAddRequest.model_validate_json(cached)

        try:

            user = await self.db.users.get_one(id=user_id)

        except ObjectNotFoundException:
            raise UserNotFoundException

        try:
            await redis_manager.set(
                key=key,
                value=user,
                expire=300,
            )
        except RedisError:
            logging.exception("Не удалось сохранить шаблон в кэш")

        return user

        

    async def get_users(self):
        return  await self.db.users.get_all_with_filter()

    async def create_user(self, user_data: UserAddRequest):
        data = await self.db.users.create(user_data)
        await self.db.commit()
        return data

    async def put_user(self, user_id: int, user_data: UserAddRequest):
        await self.db.users.edit(user_data, id=user_id)
        await self.db.commit()

    async def delete_user(self, user_id: int):
        await self.db.users.delete(id=user_id)
        await self.db.commit()

    async def patch_user(
            self, 
            user_id: int, 
            data: UserPatchRequest
    ):
        await self.db.users.edit(data, exclude_unset=True, id=user_id)
        await self.db.commit()
        return await self.db.users.get_one(id=user_id)
