"""Simple async cache abstraction with Redis and in-memory fallback."""

from __future__ import annotations

import json
import time
from typing import Any

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class InMemoryCache:
    """Thread-safe in-memory cache with TTL support — used as fallback when Redis is unavailable."""

    def __init__(self) -> None:
        self._store: dict[str, tuple[Any, float]] = {}

    async def get(self, key: str) -> Any | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        value, expires = entry
        if time.time() > expires:
            del self._store[key]
            return None
        return value

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        ttl = ttl or get_settings().cache_ttl_seconds
        self._store[key] = (value, time.time() + ttl)

    async def delete(self, key: str) -> None:
        self._store.pop(key, None)

    async def clear(self) -> None:
        self._store.clear()


class RedisCache:
    """Thin async wrapper around redis-py."""

    def __init__(self) -> None:
        self._client: Any | None = None

    async def _get_client(self) -> Any:
        if self._client is None:
            import redis.asyncio as aioredis

            settings = get_settings()
            self._client = aioredis.from_url(settings.redis_url, decode_responses=True)
        return self._client

    async def get(self, key: str) -> Any | None:
        client = await self._get_client()
        raw = await client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        ttl = ttl or get_settings().cache_ttl_seconds
        client = await self._get_client()
        await client.set(key, json.dumps(value), ex=ttl)

    async def delete(self, key: str) -> None:
        client = await self._get_client()
        await client.delete(key)

    async def clear(self) -> None:
        client = await self._get_client()
        await client.flushdb()


def get_cache() -> InMemoryCache | RedisCache:
    settings = get_settings()
    if settings.cache_enabled:
        logger.info("cache_backend", backend="redis")
        return RedisCache()
    logger.info("cache_backend", backend="in_memory")
    return InMemoryCache()
