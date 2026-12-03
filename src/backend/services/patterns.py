import logging

from redis.exceptions import RedisError

from src.backend.init import redis_manager
from src.backend.schemas.patterns import PatternsAddRequest, PatternsPatchRequest, PatternsFilters
from src.backend.services.base import BaseService
from src.backend.exceptions import ObjectNotFoundException, PatternNotFoundException        

class NotificationsService(BaseService):
    async def get_one_pattern(self, pattern_id: int):

        key = f"pattern:{pattern_id}"

        try:
            cached = await redis_manager.get(key)
        except RedisError:
            logging.exception("Redis недоступен, читаем шаблон из БД")
            cached = None

        cached = await redis_manager.get(key)

        if cached is not None:
            return PatternsAddRequest.model_validate_json(cached)

        try: 
            pattern = await self.db.patterns.get_one(id=pattern_id)

        except ObjectNotFoundException:
            raise PatternNotFoundException

        try:
            await redis_manager.set(
                key=key,
                value=pattern.model_dump_json(),
                expire=300,
            )
        except RedisError:
            logging.exception("Не удалось сохранить шаблон в кэш")

        return pattern

    async def get_patterns(self, patternsFilters: PatternsFilters):
        try:
            filtered_patterns = await self.db.patterns.get_filtered_patterns(
                name=patternsFilters.name,
                creation_date=patternsFilters.creation_date,
                keywords=patternsFilters.keywords,
            )

        except ObjectNotFoundException:
            raise PatternNotFoundException
        
        return filtered_patterns
    
    async def create_pattern(self, pattern_data: PatternsAddRequest):
        await self.check_pattern_existance()
        data = await self.db.patterns.create(pattern_data)
        await self.db.commit()
        return data

    async def delete_pattern(self, pattern_id: int):
        await self.check_pattern_existance()
        await self.db.patterns.delete(id=pattern_id)
        await self.db.commit()

    async def put_pattern(
    self,
    pattern_id:int, 
    pattern_data: PatternsAddRequest,
):
        await self.check_pattern_existance()
        await self.db.patterns.edit(pattern_data, id=pattern_id)
        await self.db.commit()

    async def patch_pattern(
    self,
    pattern_id: int,
    pattern_data: PatternsPatchRequest,
):
        await self.check_pattern_existance()
        await self.db.patterns.edit(pattern_data, exclude_unset=True, id=pattern_id)
        await self.db.commit() 

    async def check_pattern_existance(self, pattern_id: int):
        try:
            await self.db.patterns.get_one(pattern_id)

        except ObjectNotFoundException:
            raise PatternNotFoundException