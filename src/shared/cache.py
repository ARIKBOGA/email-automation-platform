"""Redis cache configuration and client."""

import json
from typing import Any, Optional

import redis.asyncio as redis

from src.shared.config import settings


class RedisCache:
    """Redis cache wrapper with async support."""

    def __init__(self):
        """Initialize Redis cache."""
        self._client: Optional[redis.Redis] = None

    async def connect(self) -> None:
        """Connect to Redis."""
        self._client = await redis.from_url(
            settings.REDIS_URL,
            password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
            encoding="utf8",
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self._client:
            await self._client.close()
            self._client = None

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self._client:
            return None
        
        value = await self._client.get(key)
        if value:
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """Set value in cache."""
        if not self._client:
            return
        
        ttl = ttl or settings.REDIS_CACHE_TTL
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        await self._client.setex(key, ttl, str(value))

    async def delete(self, key: str) -> None:
        """Delete key from cache."""
        if not self._client:
            return
        
        await self._client.delete(key)

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not self._client:
            return False
        
        return await self._client.exists(key) > 0

    async def incr(self, key: str, amount: int = 1) -> int:
        """Increment counter."""
        if not self._client:
            return 0
        
        return await self._client.incr(key, amount)

    async def expire(self, key: str, ttl: int) -> None:
        """Set expiration on key."""
        if not self._client:
            return
        
        await self._client.expire(key, ttl)

    async def clear(self, pattern: str = "*") -> None:
        """Clear keys matching pattern."""
        if not self._client:
            return
        
        keys = await self._client.keys(pattern)
        if keys:
            await self._client.delete(*keys)

    @property
    def client(self) -> Optional[redis.Redis]:
        """Get raw Redis client."""
        return self._client


# Global cache instance
cache = RedisCache()
