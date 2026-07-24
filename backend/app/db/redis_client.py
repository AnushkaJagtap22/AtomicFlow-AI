import redis.asyncio as aioredis
from app.config import get_settings
import json
import structlog

logger = structlog.get_logger()
settings = get_settings()

_redis: aioredis.Redis | None = None

async def init_redis():
    global _redis
    _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True, max_connections=20)
    await _redis.ping()
    logger.info("Redis connected")

async def close_redis():
    global _redis
    if _redis:
        await _redis.aclose()

def get_redis() -> aioredis.Redis | None:
    return _redis

async def get_redis_dep():
    return get_redis()