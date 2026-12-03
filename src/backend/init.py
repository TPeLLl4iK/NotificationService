from src.backend.config import settings
from src.backend.connectors.redis_connector import RedisManager

redis_manager = RedisManager(url=settings.REDIS_URL)