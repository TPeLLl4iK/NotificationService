import logging

import redis.asyncio as redis


import redis.asyncio as redis


class RedisManager:
    def __init__(self, url: str):
        self.redis = redis.Redis.from_url(
            url,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

    async def connect(self) -> None:
        await self.redis.ping()

    async def set(
        self,
        key: str,
        value: str,
        expire: int | None = None,
    ) -> None:
        await self.redis.set(key, value, ex=expire)

    async def get(self, key: str) -> str | None:
        return await self.redis.get(key)

    async def delete(self, key: str) -> None:
        await self.redis.delete(key)

    async def close(self) -> None:
        await self.redis.aclose()