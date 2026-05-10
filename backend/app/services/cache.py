from redis.asyncio import Redis

from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


class CacheService:
    def __init__(self) -> None:
        self.client: Redis | None = None

    async def connect(self) -> None:
        try:
            self.client = Redis.from_url(settings.redis_url, decode_responses=True)
            await self.client.ping()
        except Exception as exc:
            logger.warning(f"Redis unavailable, continuing without cache: {exc}")
            self.client = None

    async def close(self) -> None:
        if self.client:
            await self.client.close()

    async def get(self, key: str) -> str | None:
        if not self.client:
            return None
        return await self.client.get(key)

    async def set(self, key: str, value: str, ttl: int = 60) -> None:
        if self.client:
            await self.client.set(key, value, ex=ttl)


cache_service = CacheService()
